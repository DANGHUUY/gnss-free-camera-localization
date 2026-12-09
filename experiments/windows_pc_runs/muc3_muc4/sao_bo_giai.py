"""Create the ablation copy with the six half-plane gates and two ring gates explicit."""
from pathlib import Path
d=Path(__file__).resolve().parent
src=(d/'google_colab_v3.py').read_text(encoding='utf-8-sig')
a=src.replace('\ndef _solve_v7_core(', '\nENABLE_HALF_PLANE = True\nENABLE_EXTRA_RINGS = True\n\ndef _solve_v7_core(',1)
def edit(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
for indent,unit in [(4,'unit_a'),(8,'ring_unit')]:
    pref=' '*indent
    line=pref+f'cands = np.vstack([cands] + [centroid[None, :] + k * span_l * {unit} for k in (0.5, 1.0, 2.0, 4.0, 8.0)])'
    edit(line,pref+'if ENABLE_EXTRA_RINGS:\n    '+line)
edit('    valid_mask = half_plane_ok(cands)','    valid_mask = half_plane_ok(cands) if ENABLE_HALF_PLANE else np.ones(len(cands), dtype=bool)')
edit('    is_feas_all = half_plane_ok(xy_all)','    is_feas_all = half_plane_ok(xy_all) if ENABLE_HALF_PLANE else np.ones(n_starts, dtype=bool)')
a,n=(a.replace('        if np.any(bad_hp):','        if ENABLE_HALF_PLANE and np.any(bad_hp):'),a.count('        if np.any(bad_hp):'))
assert n==2
edit('        sxy = cands[vmask] if np.any(vmask) else cands','        sxy = cands[vmask] if ENABLE_HALF_PLANE and np.any(vmask) else cands')
edit('    p_all = np.full(K_tot, fixed_pitch, dtype=float)', '    if not ENABLE_HALF_PLANE:\n        is_feas_all = np.ones(K_tot, dtype=bool)\n    p_all = np.full(K_tot, fixed_pitch, dtype=float)')
assert a.count('ENABLE_HALF_PLANE')==7 and a.count('ENABLE_EXTRA_RINGS')==3
(d/'bo_giai_bat_tat.py').write_text(a, encoding='utf-8')

