"""방 ID와 화면 모듈을 연결합니다."""

from rooms.sample_room import SampleRoom
from rooms.fraction_workshop import FractionWorkshop
from rooms.unit_fraction_shop import UnitFractionShop
from rooms.placeholders import (
    CompareArena, DetectiveSquad, NumberlineTown,
    SharingWorkshop, TransformFactory,
)

ROOM_CLASSES = [
    SharingWorkshop, FractionWorkshop, UnitFractionShop, TransformFactory,
    NumberlineTown, CompareArena, DetectiveSquad, SampleRoom,
]
ROOMS = {room().meta["id"]: room for room in ROOM_CLASSES}


def get_room(room_id: str | None):
    room_class = ROOMS.get(room_id)
    return room_class() if room_class else None
