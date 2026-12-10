"""剧集总集数自动识别时，搜索召回不能退回每频道 12 条。"""

from __future__ import annotations

import unittest

from app.services.subscription import (
    SUBSCRIPTION_SEARCH_DEFAULT_TV_EPISODE_BUDGET,
    _build_subscription_search_limits,
)


class SubscriptionSearchLimitsTest(unittest.TestCase):
    def test_tv_auto_total_uses_default_episode_budget_not_twelve(self):
        limits = _build_subscription_search_limits(
            {"media_type": "tv", "title": "此刻的生活", "season": 1},
            total_episodes=0,
        )
        self.assertEqual(limits["episode_total"], 0)
        self.assertEqual(limits["episode_budget"], SUBSCRIPTION_SEARCH_DEFAULT_TV_EPISODE_BUDGET)
        self.assertEqual(limits["channel_limit_per_keyword"], SUBSCRIPTION_SEARCH_DEFAULT_TV_EPISODE_BUDGET * 5)
        self.assertGreater(limits["channel_limit_per_keyword"], 12)
        self.assertEqual(limits["pansou_limit_per_keyword"], SUBSCRIPTION_SEARCH_DEFAULT_TV_EPISODE_BUDGET * 10)

    def test_tv_known_total_still_scales_by_episode_count(self):
        limits = _build_subscription_search_limits(
            {"media_type": "tv", "title": "某剧", "season": 1, "total_episodes": 12},
            total_episodes=12,
        )
        self.assertEqual(limits["episode_total"], 12)
        self.assertEqual(limits["episode_budget"], 12)
        self.assertEqual(limits["channel_limit_per_keyword"], 60)

    def test_movie_keeps_compact_channel_limit(self):
        limits = _build_subscription_search_limits(
            {"media_type": "movie", "title": "某电影"},
            total_episodes=0,
        )
        self.assertEqual(limits["episode_total"], 0)
        self.assertEqual(limits["episode_budget"], 0)
        self.assertEqual(limits["channel_limit_per_keyword"], 12)


if __name__ == "__main__":
    unittest.main()
