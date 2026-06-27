"""Intersection renderer — queue-position vehicles and signal state."""

import streamlit.components.v1 as components

from core.vehicle import LANE_DIRECTION


def vehicles_from_counts(traffic_data: dict[str, int]) -> list[dict]:
    """Fallback vehicle layout when full queue sim is not attached."""
    vehicles = []
    for lane, count in traffic_data.items():
        for i in range(min(count, 10)):
            vehicles.append(
                {
                    "lane": lane,
                    "direction": LANE_DIRECTION[lane],
                    "position": 15 + i * 8,
                    "color": "#6B7280",
                    "moving": False,
                    "is_emergency": False,
                }
            )
    return vehicles


def _resolve_signal_state(signal_state: str):
    emergency = signal_state == "EMERGENCY_OVERRIDE"
    base = signal_state
    return base, emergency


def _vehicle_css(vehicle: dict) -> str:
    direction = vehicle["direction"]
    pos = vehicle["position"]
    color = vehicle["color"]
    moving = vehicle.get("moving", False)
    is_em = vehicle.get("is_emergency", False)

    anim = ""
    if moving:
        anim_map = {
            "north": "moving-north",
            "south": "moving-south",
            "east": "moving-east",
            "west": "moving-west",
        }
        anim = anim_map.get(direction, "")

    border = "2px solid #FFD700" if is_em else "none"
    em_icon = '<span class="em-icon">🚑</span>' if is_em else ""

    if direction == "north":
        top = min(52, 2 + pos * 0.52)
        return f"""
        <div class="car {anim}" style="top:{top}%;left:47%;background:{color};
             border:{border};">{em_icon}</div>"""

    if direction == "south":
        bottom = min(52, 2 + pos * 0.52)
        return f"""
        <div class="car {anim}" style="bottom:{bottom}%;left:49%;background:{color};
             border:{border};">{em_icon}</div>"""

    if direction == "east":
        right = min(48, 2 + pos * 0.46)
        return f"""
        <div class="car {anim}" style="top:45%;right:{right}%;background:{color};
             border:{border};">{em_icon}</div>"""

    left = min(48, 2 + pos * 0.46)
    return f"""
    <div class="car {anim}" style="top:51%;left:{left}%;background:{color};
         border:{border};">{em_icon}</div>"""


def _signal_colors(base_state: str, emergency: bool) -> tuple[str, str]:
    ns_color = "#FF3333"
    ew_color = "#FF3333"

    if base_state == "NS_GREEN" or (
        emergency and base_state == "EMERGENCY_OVERRIDE"
    ):
        ns_color = "#00FF66"
    elif base_state == "NS_YELLOW":
        ns_color = "#FFD700"
    elif base_state == "EW_GREEN":
        ew_color = "#00FF66"
    elif base_state == "EW_YELLOW":
        ew_color = "#FFD700"
    elif base_state == "ALL_RED":
        pass
    elif base_state == "EMERGENCY_OVERRIDE":
        ns_color = ew_color = "#00FF66"

    return ns_color, ew_color


def draw_intersection(
    signal_state: str,
    vehicles: list[dict],
    traffic_data: dict[str, int],
    *,
    emergency_lane: str | None = None,
    intersection_label: str | None = None,
    blocked_lane: str | None = None,
):
    base_state, emergency = _resolve_signal_state(signal_state)
    ns_color, ew_color = _signal_colors(base_state, emergency)

    if emergency and emergency_lane:
        axis = "NS" if emergency_lane in ("North", "South") else "EW"
        if axis == "NS":
            ns_color, ew_color = "#00FF66", "#FF3333"
        else:
            ns_color, ew_color = "#FF3333", "#00FF66"

    cars_html = "".join(_vehicle_css(v) for v in vehicles)

    stop_lines = """
    <div class="stop-line stop-ns"></div>
    <div class="stop-line stop-ew"></div>
    """

    blocked_html = ""
    if blocked_lane:
        blocked_html = f"""
        <div class="blocked-banner">ACCIDENT — {blocked_lane} blocked</div>
        """

    emergency_banner = ""
    if emergency and emergency_lane:
        emergency_banner = f"""
        <div class="emergency-banner">
            EMERGENCY OVERRIDE — {emergency_lane}
        </div>
        """

    label_title = intersection_label or ""

    html_code = f"""
    <html>
    <head>
    <style>
    body {{ margin: 0; background: #0E1117; overflow: hidden; font-family: Arial, sans-serif; }}
    .intersection-container {{
        position: relative; width: 100%; height: 580px;
        background: #0E1117; overflow: hidden; border-radius: 16px;
        border: 1px solid #1F2937;
    }}
    .horizontal-road {{ position: absolute; top: 42%; width: 100%; height: 120px; background: #2D3748; }}
    .vertical-road {{ position: absolute; left: 42%; width: 120px; height: 100%; background: #2D3748; }}
    .lane-line-horizontal {{ position: absolute; top: 48%; width: 100%; border-top: 3px dashed #64748B; }}
    .lane-line-vertical {{ position: absolute; left: 48%; height: 100%; border-left: 3px dashed #64748B; }}
    .stop-line {{ position: absolute; background: rgba(255,255,255,0.35); z-index: 4; }}
    .stop-ns {{ top: 38%; left: 46%; width: 8%; height: 3px; }}
    .stop-ew {{ top: 46%; left: 38%; width: 3px; height: 8%; }}
    .signal {{ position: absolute; width: 32px; height: 32px; border-radius: 50%; z-index: 10; }}
    .signal-top {{ top: 34%; left: 48%; background: {ns_color}; box-shadow: 0 0 24px {ns_color}; }}
    .signal-bottom {{ bottom: 34%; left: 48%; background: {ns_color}; box-shadow: 0 0 24px {ns_color}; }}
    .signal-left {{ top: 48%; left: 34%; background: {ew_color}; box-shadow: 0 0 24px {ew_color}; }}
    .signal-right {{ top: 48%; right: 34%; background: {ew_color}; box-shadow: 0 0 24px {ew_color}; }}
    .car {{
        position: absolute; width: 50px; height: 26px; border-radius: 8px;
        z-index: 6; box-sizing: border-box; display: flex; align-items: center;
        justify-content: center;
    }}
    .em-icon {{ font-size: 14px; }}
    .moving-north {{ animation: moveNorth 4s linear infinite; }}
    .moving-south {{ animation: moveSouth 4s linear infinite; }}
    .moving-east {{ animation: moveEast 4s linear infinite; }}
    .moving-west {{ animation: moveWest 4s linear infinite; }}
    @keyframes moveNorth {{ from {{ transform: translateY(0); }} to {{ transform: translateY(100px); }} }}
    @keyframes moveSouth {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-100px); }} }}
    @keyframes moveEast {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-160px); }} }}
    @keyframes moveWest {{ from {{ transform: translateX(0); }} to {{ transform: translateX(160px); }} }}
    .traffic-label {{ position: absolute; color: #E5E7EB; font-size: 14px; font-weight: 600; z-index: 15; }}
    .north-label {{ top: 1%; left: 44%; }}
    .south-label {{ bottom: 1%; left: 44%; }}
    .east-label {{ top: 44%; right: 1%; }}
    .west-label {{ top: 44%; left: 1%; }}
    .emergency-banner {{
        position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
        background: rgba(220,38,38,0.95); color: white; padding: 8px 16px;
        border-radius: 10px; font-weight: bold; font-size: 13px; z-index: 20;
        animation: pulse 1s ease-in-out infinite; border: 2px solid #FFD700;
    }}
    .blocked-banner {{
        position: absolute; top: 12%; left: 50%; transform: translateX(-50%);
        background: rgba(120,53,15,0.9); color: #FDE68A; padding: 6px 14px;
        border-radius: 8px; font-size: 12px; font-weight: bold; z-index: 19;
    }}
    .intersection-title {{
        position: absolute; top: 2%; right: 2%; color: #00FFA3;
        font-size: 12px; font-weight: bold; z-index: 15;
    }}
    @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.8; }} }}
    </style>
    </head>
    <body>
    <div class="intersection-container">
        {f'<div class="intersection-title">{label_title}</div>' if label_title else ''}
        {blocked_html}
        {emergency_banner}
        <div class="horizontal-road"></div>
        <div class="vertical-road"></div>
        <div class="lane-line-horizontal"></div>
        <div class="lane-line-vertical"></div>
        {stop_lines}
        <div class="signal signal-top"></div>
        <div class="signal signal-bottom"></div>
        <div class="signal signal-left"></div>
        <div class="signal signal-right"></div>
        {cars_html}
        <div class="traffic-label north-label">N: {traffic_data.get('North', 0)}</div>
        <div class="traffic-label south-label">S: {traffic_data.get('South', 0)}</div>
        <div class="traffic-label east-label">E: {traffic_data.get('East', 0)}</div>
        <div class="traffic-label west-label">W: {traffic_data.get('West', 0)}</div>
    </div>
    </body>
    </html>
    """

    components.html(html_code, height=580, scrolling=False)
