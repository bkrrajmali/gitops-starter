"""List unattached AWS EBS volumes and save them to CSV. Read-only: deletes nothing.

Usage: python unused_disks.py --region ap-south-1 --out unused.csv
Needs AWS credentials with ec2:DescribeVolumes.
"""
import argparse
import csv

FIELDS = ["id", "size_gb", "type", "created", "name"]


def find_unused(ec2):
    pages = ec2.get_paginator("describe_volumes").paginate(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    rows = []
    for page in pages:
        for v in page["Volumes"]:
            tags = {t["Key"]: t["Value"] for t in v.get("Tags", [])}
            rows.append({
                "id": v["VolumeId"], "size_gb": v["Size"], "type": v["VolumeType"],
                "created": v["CreateTime"].date().isoformat(), "name": tags.get("Name", ""),
            })
    return sorted(rows, key=lambda r: r["size_gb"], reverse=True)


def main():
    import boto3

    p = argparse.ArgumentParser()
    p.add_argument("--region", default="ap-south-1")
    p.add_argument("--out", default="unused.csv")
    a = p.parse_args()
    rows = find_unused(boto3.client("ec2", region_name=a.region))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} unattached volumes, {sum(r['size_gb'] for r in rows)} GB -> {a.out}")


if __name__ == "__main__":
    main()
