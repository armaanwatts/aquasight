"""Single citizen place registry. Sandbox retains its original three fictional pilot areas."""
import json
from pathlib import Path

PLACE_LIST = json.loads(Path(__file__).with_name('places.json').read_text())
PLACES = {p['id']: (p['lat'], p['lon']) for p in PLACE_LIST}
