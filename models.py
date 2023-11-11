from pydantic import BaseModel
from typing import Optional, Union

class KeyLock(BaseModel):
    id : Union[int, None] = None
    token: str
    locked: bool = None
    doorno: int


class NFCTag(BaseModel):
    tagTrue: bool
    tagval: str
        

id_count = 0
def auto_id():
    global id_count
    id_count += 1
    return id_count 