"""Round-trip a client point on a scaled display."""

from basira import auto

window = auto.active
if window:
    centre = window.client_rect.center
    local = window.to_client(*centre)
    print("Screen", centre, "client", local, "back", window.to_screen(*local))
