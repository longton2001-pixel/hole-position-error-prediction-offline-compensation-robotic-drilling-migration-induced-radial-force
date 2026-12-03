"""Scalar radial-force solver and per-revolution trajectory from the study. """

import numpy as np
from numba import njit


@njit(cache=True)
def force_at(z, cmax, hp, hc, kx, ky, kxy, ox, oy, ex, ey):
    part=max(0.,min(1.,z/(5./2.7474774194546216)))**2
    cap=cmax*part
    gx=kx*(ex-ox)+kxy*(ey-oy)
    gy=kxy*(ex-ox)+ky*(ey-oy)
    ux,uy=ox,oy
    if gx*gx+gy*gy>cap*cap:
        a,d,b,c=kx+hp*part,ky+hp*part,kxy+hc*part,kxy-hc*part
        if cap<=1e-20:
            det=a*d-b*c
            ux+=(d*gx-b*gy)/det
            uy+=(a*gy-c*gx)/det
        else:
            ref=(a+d)*.5
            lo,hi=0.,1.
            for _ in range(48):
                frac=(lo+hi)*.5
                f=1.-frac
                aa,dd,bb,cc=f*a+frac*ref,f*d+frac*ref,f*b,f*c
                det=aa*dd-bb*cc
                vx=(dd*gx-bb*gy)/det
                vy=(aa*gy-cc*gx)/det
                if (frac*ref)**2*(vx*vx+vy*vy)<cap*cap:
                    lo=frac
                else:
                    hi=frac
            ux+=f*vx
            uy+=f*vy
    return kx*(ux-ex)+kxy*(uy-ey),kxy*(ux-ex)+ky*(uy-ey),ux,uy


@njit(cache=True)
def trajectory(params, stiffness, axial_coupling, compliance, offsets, thrust, command_depth,
               contact_thrust, feed_rev):
    """Use the project's scalar planar solver on each original, variable-length history."""
    tip = 5.0 / 2.7474774194546216
    history = np.empty((len(thrust), 2))
    for i in range(len(stiffness)):
        kx, ky, kxy = stiffness[i, 0, 0], stiffness[i, 1, 1], stiffness[i, 0, 1]
        old_x, old_y = 0., 0.
        for j in range(offsets[i], offsets[i+1]):
            T = thrust[j]
            free_x, free_y = axial_coupling[i, 0]*T, axial_coupling[i, 1]*T
            cap = params[0]*max(T, 0.)/100.
            hp, hc = params[1]*max(T, 0.)/feed_rev[i], params[2]*max(T, 0.)/feed_rev[i]
            z_axial = command_depth[j]-compliance[i, 2, 2]*(T-contact_thrust[i])
            args = (cap, hp, hc, kx, ky, kxy, old_x, old_y, free_x, free_y)
            fx, fy, _, _ = force_at(tip, *args)
            z = z_axial-compliance[i, 2, 0]*fx-compliance[i, 2, 1]*fy
            if z < tip:
                if z_axial <= 0.:
                    z = 0.
                else:
                    lo, hi = 0., max(5., z_axial+5.)
                    for _ in range(40):
                        mid = (lo+hi)*.5
                        fx, fy, _, _ = force_at(mid, *args)
                        if mid-z_axial+compliance[i, 2, 0]*fx+compliance[i, 2, 1]*fy > 0.:
                            hi = mid
                        else:
                            lo = mid
                    z = (lo+hi)*.5
            fx, fy, old_x, old_y = force_at(z, *args)
            history[j, 0], history[j, 1] = fx, fy
    return history


def terminal(history, data):
    return np.add.reduceat(data["platform_weight"][:, None]*history, data["offsets"][:-1], axis=0)
