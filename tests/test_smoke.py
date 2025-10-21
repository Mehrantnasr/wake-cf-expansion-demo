def test_imports_and_functions():
    import importlib
    wf = importlib.import_module('src.wake_formulas')
    u = wf.gaussian_U_over_Uinf_centerline(6*120.0, 120.0, 0.8, 0.08)
    assert 0.0 < u < 1.0
