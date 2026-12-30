from datetime import datetime

from unused_disks import find_unused


class FakeEC2:
    def get_paginator(self, name):
        assert name == "describe_volumes"
        return self

    def paginate(self, Filters):
        assert Filters[0]["Values"] == ["available"]
        base = {"VolumeType": "gp3", "CreateTime": datetime(2026, 1, 2)}
        yield {"Volumes": [{**base, "VolumeId": "vol-1", "Size": 10}]}
        yield {"Volumes": [{**base, "VolumeId": "vol-2", "Size": 50,
                            "Tags": [{"Key": "Name", "Value": "old-db"}]}]}


def test_reads_all_pages_and_sorts():
    rows = find_unused(FakeEC2())
    assert [r["id"] for r in rows] == ["vol-2", "vol-1"]
    assert rows[0]["name"] == "old-db" and rows[1]["name"] == ""
