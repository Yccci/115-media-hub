"""目标目录已落盘集数：单文件区间名不能冒充整季已齐。

背景：文件名写成 ``E01-E18`` / 「更新至18集」时，解析会展开成 1..18。
若把展开结果直接记成「目录已有」，E7 之前的真缺集会被跳过，手动追更
只会反复试 E7-E18 这些已有单集分享。
"""

from __future__ import annotations

import unittest
from unittest import mock

from app.services.subscription_episode import (
    _episodes_proven_by_existing_file,
    _extract_task_episodes_from_file_entry,
    _scan_115_existing_tv_episodes,
)


def build_tv_task(**overrides):
    task = {
        "name": "此刻的生活 (2026)",
        "title": "此刻的生活",
        "year": "2026",
        "media_type": "tv",
        "provider": "115",
        "season": 1,
        "savepath": "影视/电视剧/此刻的生活 (2026)",
    }
    task.update(overrides)
    return task


class EpisodesProvenByExistingFileTest(unittest.TestCase):
    def test_single_episode_file_still_counts(self):
        task = build_tv_task()
        proven = _episodes_proven_by_existing_file(task, "此刻的生活.S01E12.mkv")
        self.assertEqual(proven, {12})

    def test_range_filename_only_keeps_anchor_episode(self):
        task = build_tv_task()
        raw = _extract_task_episodes_from_file_entry(task, "此刻的生活.E01-E18.mkv")
        self.assertTrue(len(raw) > 1)
        proven = _episodes_proven_by_existing_file(task, "此刻的生活.E01-E18.mkv")
        self.assertEqual(proven, {max(raw)})
        self.assertEqual(proven, {18})

    def test_updated_to_n_title_does_not_mark_earlier_episodes_present(self):
        task = build_tv_task()
        proven = _episodes_proven_by_existing_file(task, "此刻的生活更新至18集.mkv")
        # 无论解析成单集 18 还是区间，都不该证明 E1-E17 已落盘
        self.assertTrue(proven <= {18})
        self.assertNotIn(1, proven)
        self.assertNotIn(7, proven)


class ExistingFolderScanRangeInflationTest(unittest.TestCase):
    def test_scan_does_not_treat_range_pack_as_full_season(self):
        task = build_tv_task()
        entries = [
            {"name": "此刻的生活.E01-E18.mkv", "is_dir": False, "id": "pack"},
            {"name": "此刻的生活.S01E12.mkv", "is_dir": False, "id": "e12"},
            {"name": "此刻的生活.S01E18.mkv", "is_dir": False, "id": "e18"},
        ]
        with mock.patch(
            "app.services.subscription_episode.list_115_entries",
            return_value=entries,
        ):
            result = _scan_115_existing_tv_episodes("cookie", "cid-root", task)
        episodes = set(result["episodes"])
        self.assertEqual(episodes, {12, 18})
        self.assertNotIn(1, episodes)
        self.assertNotIn(7, episodes)


if __name__ == "__main__":
    unittest.main()
