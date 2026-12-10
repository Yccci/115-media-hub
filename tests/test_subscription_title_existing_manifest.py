"""标题集数目录已有时，仍应用分享清单复核缺集。

背景：频道标题常写成「更新至18集」，分享本身持续追加 E19+。
若只按标题集数判定「目标目录已存在」并跳过，就永远打不开分享，缺集补不进来。
"""

from __future__ import annotations

import unittest

from app.services.subscription_episode import (
    _expand_candidate_episodes_with_manifest,
    _extract_manifest_covered_episodes,
    _manifest_missing_episode_values,
)


class ManifestCoveredEpisodesTest(unittest.TestCase):
    def test_reads_covered_episodes_field(self):
        covered = _extract_manifest_covered_episodes({"covered_episodes": [18, 19, "20", 0, "x"]})
        self.assertEqual(covered, {18, 19, 20})

    def test_falls_back_to_file_episode_lists(self):
        covered = _extract_manifest_covered_episodes(
            {
                "files": [
                    {"name": "E18.mkv", "episodes": [18]},
                    {"name": "E19.mkv", "episodes": [19]},
                    {"name": "poster.jpg", "episodes": []},
                ]
            }
        )
        self.assertEqual(covered, {18, 19})

    def test_respects_episode_upper_bound(self):
        covered = _extract_manifest_covered_episodes(
            {"covered_episodes": [17, 18, 19, 30]},
            episode_upper_bound=18,
        )
        self.assertEqual(covered, {17, 18})


class ManifestMissingEpisodesTest(unittest.TestCase):
    def test_returns_only_missing_against_existing_folder(self):
        missing = _manifest_missing_episode_values(
            {"covered_episodes": [16, 17, 18, 19, 20]},
            existing_episodes={1, 2, 3, 16, 17, 18},
        )
        self.assertEqual(missing, {19, 20})

    def test_empty_when_manifest_fully_covered(self):
        missing = _manifest_missing_episode_values(
            {"covered_episodes": [17, 18]},
            existing_episodes=set(range(1, 19)),
        )
        self.assertEqual(missing, set())

    def test_empty_when_manifest_has_no_episodes(self):
        missing = _manifest_missing_episode_values({"files": []}, existing_episodes={1, 2})
        self.assertEqual(missing, set())


class ExpandCandidateFromManifestTest(unittest.TestCase):
    def test_expands_single_episode_title_into_manifest_range(self):
        # 标题只标到 E18，清单实际有 E18-E20
        candidate = {"episode": 18, "range_start": 0, "range_end": 0, "score": 126}
        merged = _expand_candidate_episodes_with_manifest(candidate, {18, 19, 20})
        self.assertEqual(merged, {18, 19, 20})
        self.assertEqual(candidate["episode"], 20)
        self.assertEqual(candidate["range_start"], 18)
        self.assertEqual(candidate["range_end"], 20)

    def test_keeps_title_episodes_when_manifest_empty(self):
        candidate = {"episode": 18, "range_start": 0, "range_end": 0}
        merged = _expand_candidate_episodes_with_manifest(candidate, set())
        self.assertEqual(merged, {18})
        self.assertEqual(candidate["episode"], 18)
        self.assertEqual(candidate["range_start"], 18)
        self.assertEqual(candidate["range_end"], 18)

    def test_missing_check_sees_expanded_range(self):
        from app.services.subscription_episode import _candidate_missing_episode_values

        candidate = {"episode": 18, "range_start": 0, "range_end": 0}
        _expand_candidate_episodes_with_manifest(candidate, {18, 19, 20})
        missing = _candidate_missing_episode_values(
            candidate,
            existing_episodes=set(range(1, 19)),
        )
        self.assertEqual(missing, {19, 20})


if __name__ == "__main__":
    unittest.main()
