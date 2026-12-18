"""Orphaned files stay in quarantine for the full time, however old they are. Run: python3 test_orphaned.py"""
import os
import tempfile
import time
from types import SimpleNamespace

from src import util
from src.torrentmanager import TorrentManager

DAY = 24 * 60 * 60

with tempfile.TemporaryDirectory() as tmp:
    save, quarantine = os.path.join(tmp, "complete"), os.path.join(tmp, "orphaned")
    os.makedirs(save)
    os.makedirs(quarantine)
    for name, age in (("seeding.mkv", 60), ("old.mkv", 60), ("new.mkv", 1)):
        path = os.path.join(save, name)
        open(path, "w").close()
        os.utime(path, (time.time() - age * DAY,) * 2)

    util.Config_Manager = {"orphaned_files": {
        "move_orphaned": True, "move_orphaned_after_days": 7, "remove_orphaned_age_days": 30,
        "orphan_destination": quarantine, "excluded_save_paths": [],
    }}
    manager = TorrentManager.__new__(TorrentManager)  # skip __init__, which connects to qBittorrent
    manager.dry_run = False
    manager.torrent_info_list = {"hash": SimpleNamespace(
        save_path_host=util.format_path(save), torrent_files=[{"name": "seeding.mkv"}])}

    start = time.time()
    util.Current_Time = start
    manager.move_orphaned()
    manager.remove_orphaned()
    assert sorted(os.listdir(save)) == ["new.mkv", "seeding.mkv"]
    assert os.listdir(quarantine) == ["old.mkv"], "deleted in the same run it was moved"

    util.Current_Time = start + 29 * DAY
    manager.remove_orphaned()
    assert os.listdir(quarantine) == ["old.mkv"], "deleted too early"

    util.Current_Time = start + 31 * DAY
    manager.remove_orphaned()
    assert os.listdir(quarantine) == [], "never deleted"

print("\nOK")
