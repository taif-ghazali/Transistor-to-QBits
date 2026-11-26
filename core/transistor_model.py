def simulate_transistor(vin, threshold, rb, rl, vcc, beta=100, vled=2.0, vcesat=0.2):
    """Simplified educational model of an NPN transistor switch.

    This is a transparent approximation for displaying estimated readings.
    It is not the SPICE model used by CircuitJS.
    """
    ib = max(0.0, (vin - threshold) / rb)
    load_limit = max(0.0, (vcc - vled - vcesat) / rl)
    base_limit = beta * ib
    ic = min(base_limit, load_limit)

    if vin <= threshold:
        state = "CUTOFF"
        ic = 0.0
    elif base_limit >= load_limit:
        state = "SATURATION"
    else:
        state = "ACTIVE"

    vce = vcc if state == "CUTOFF" else (
        vcesat if state == "SATURATION" else vcc - vled - ic * rl
    )
    vbe = min(max(vin, 0.0), threshold) if vin > 0 else 0.0

    return {
        "ib": ib,
        "ic": ic,
        "vbe": vbe,
        "vce": vce,
        "state": state,
        "led_on": state != "CUTOFF" and ic > 0,
    }
