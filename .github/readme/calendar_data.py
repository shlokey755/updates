"""The contribution calendar as a grid of Sunday-first week columns."""
from __future__ import annotations

import datetime as dt


class Calendar:
    def __init__(self, days: list[tuple[dt.date, int]], sample: bool = False):
        if not days:
            raise ValueError("the contribution calendar is empty")
        self.days = sorted(days)
        self.sample = sample

        # Sunday-first week columns, like the GitHub profile graph.
        self.weeks: list[list[int | None]] = []
        week: list[int | None] = [None] * ((self.days[0][0].weekday() + 1) % 7)
        for _, count in self.days:
            week.append(count)
            if len(week) == 7:
                self.weeks.append(week)
                week = []
        if week:
            self.weeks.append(week + [None] * (7 - len(week)))

        counts = [count for _, count in self.days]
        self.total = sum(counts)
        self.active_days = sum(1 for count in counts if count > 0)
        self.busiest = max(counts)
        self.max_count = max(1, self.busiest)

    def level(self, count: int | None) -> int:
        """0 for an empty day, 1-4 for increasingly busy days."""
        if not count:
            return 0
        ratio = count / self.max_count
        return 1 if ratio <= 0.25 else 2 if ratio <= 0.5 else 3 if ratio <= 0.75 else 4

    @classmethod
    def from_profile(cls, data: dict) -> "Calendar":
        """Build the calendar from data/profile.json (weeks of [date, weekday, count])."""
        days = [
            (dt.date.fromisoformat(day[0]), int(day[2]))
            for week in data["calendar"]["weeks"]
            for day in week
        ]
        return cls(days, bool(data.get("sample")))
