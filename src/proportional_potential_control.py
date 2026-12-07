import constants as const
import numpy as np


def linear_stepping(x:float, y:float, x0:float, y0:float):
    """
    Returns potential values based on input locations,
    Potential is linearly proportional to the difference between the points,
    x = particle x position
    y = particle y position
    x_0 = destination x position
    y_0 = destination y position.
    """
    
    return [max(0,(x-x0)/const.L),
            max(0,(x0-x)/const.L),
            max(0,(y-y0)/const.L),
            max(0,(y0-y)/const.L)]



def exponential_stepping(x:float, y:float, x0:float, y0:float):
    """
    Returns potential values based on input locations,
    Potential is exponentially proportional to the difference between the points,
    x = particle x position
    y = particle y position
    x_0 = destination x position
    y_0 = destination y position.
    """
    
    return [max(0,(1-(np.e**((x0-x))))),
            max(0,(1-(np.e**((x-x0))))),
            max(0,(1-(np.e**((y0-y))))),
            max(0,(1-(np.e**((y-y0)))))]



def pid_stepping(x:float, y:float, x0:float, y0:float, state:dict):
    """
    Returns potential values based on input locations,
    Uses a proportional integral derivative controller to find appropriate potential values
    x = particle x position
    y = particle y position
    x_0 = destination x position
    y_0 = destination y position.
    """

    # find control signal
    error = np.array([(x0-x),(y0-y)])
    state["integral"] = state.get("integral", 0) + error * const.dt
    derivative = (error - state.get("prev_error", error)) / const.dt
    state["prev_error"] = error
    signal = const.kp * error + const.ki * state["integral"] + const.kd * derivative

    # init sensitivity matrix
    # sums over odd numbers 1-199
    a = np.arange(1, 200, 2) * np.pi
    X, Y = x/const.L, y/const.L

    # sinh(a*s)/sinh(a) and cosh(a*s)/sinh(a)
    def ratios(s):
        grow, decay = np.exp(-a * (1 - s)), np.exp(-a * (1 + s))
        norm = -np.expm1(-2 * a)
        return (grow - decay) / norm, (grow + decay) / norm

    # height-dependence factors (sinh and cosh ratios) for each side's series
    # B/T/L/R = bottom, top, left, right; one value per odd n
    sB, cB = ratios(1 - Y)
    sT, cT = ratios(Y)
    sL, cL = ratios(1 - X)
    sR, cR = ratios(X)

    # along-the-side factors: x for bottom/top, y for left/right
    sx, cx = np.sin(a * X), np.cos(a * X)
    sy, cy = np.sin(a * Y), np.cos(a * Y)

    # field at the particle per volt on each side
    # rows are Ex, Ey; columns are bottom, top, left, right.
    # each @ is a dot product that sums the series over n.
    A = (4 / const.L) * np.array([
        [-sB @ cx, -sT @ cx, cL @ sy, -cR @ sy],
        [cB @ sx, -cT @ sx, -sL @ cy, -sR @ cy],
    ])

    # return voltage [R,L,T,B]
    return (np.linalg.pinv(A) @ (signal / const.particle_charge)).tolist()[::-1]
