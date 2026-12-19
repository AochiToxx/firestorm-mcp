import struct

import pytest

from firestorm_mcp.assets import inspect_asset


@pytest.mark.parametrize("size", [0, 1, 11, 12, 13, 19])
def test_short_glb_reports_which_header_is_incomplete(tmp_path, size):
    path = tmp_path / "partial.glb"
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, size)[:size].ljust(size, b"\0"))
    expected = "Invalid GLB v2 header" if size < 12 else "Invalid GLB JSON chunk"
    with pytest.raises(ValueError, match=expected):
        inspect_asset(str(path))


def test_complete_glb_still_reports_local_metadata(tmp_path):
    path = tmp_path / "complete.glb"
    payload = b'{"asset":{"version":"2.0"}} '
    path.write_bytes(struct.pack("<4sIIII", b"glTF", 2, 20 + len(payload), len(payload), 0x4E4F534A) + payload)
    record = inspect_asset(str(path))
    assert record["asset"] == {"version": "2.0"}
    assert record["simulator_verified"] is False
