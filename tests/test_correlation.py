#!/usr/bin/env python3
"""Golden-Run Correlation Tests"""
import json,os,sys,tempfile;from pathlib import Path;import numpy as np;import pytest
sys.path.insert(0,os.path.dirname(__file__)+"/..")
from statistical_analysis import pearson_correlation,spearman_correlation,mean_absolute_error,root_mean_square_error,bland_altman_analysis,confidence_interval_95,regression_analysis,kolmogorov_smirnov_test,cohens_d_effect_size
from data_schemas import validate_data,SimulatedResultSchema,RadiationResultSchema

class TestStats:
    def test_pearson(self): r,p=pearson_correlation(np.array([99.5,99.6,99.7]),np.array([99.4,99.5,99.6]));assert r>0.99
    def test_mae(self): assert mean_absolute_error(np.array([99.5,99.7]),np.array([99.3,99.5]))==pytest.approx(0.2,abs=0.01)
    def test_rmse_zero(self): assert root_mean_square_error(np.array([1.0,2.0]),np.array([1.0,2.0]))==0.0
    def test_ba(self): ba=bland_altman_analysis(np.array([99.5,99.7,99.9]),np.array([99.4,99.6,99.8]));assert abs(ba["mean_diff"])<0.5
    def test_ci(self): ci=confidence_interval_95(np.random.default_rng(42).normal(0,1,100));assert ci["lower"]<ci["upper"]
    def test_ks_same(self): _,p=kolmogorov_smirnov_test(np.random.default_rng(42).normal(0,1,100),np.random.default_rng(43).normal(0,1,100));assert p>0.05
    def test_cohens(self): d=cohens_d_effect_size(np.array([99.5,99.6,99.7]),np.array([99.4,99.5,99.6]));assert abs(d)<1.0

class TestSchemas:
    def test_sim_ok(self): assert validate_data({"metadata":{"framework_version":"2.4.1","timestamp":"t"},"campaigns":[]},SimulatedResultSchema)
    def test_rad_ok(self): assert validate_data({"metadata":{"facility":"LANSCE","particle_type":"n","energy_mev":14},"beam_runs":[]},RadiationResultSchema)
    def test_sim_fail(self): pytest.raises(ValueError,validate_data,{"metadata":{}},SimulatedResultSchema,"x")

class TestEngine:
    def test_full(self):
        sd=Path(__file__).parent.parent/"sample_data"
        if not (sd/"simulated_results.json").exists(): pytest.skip("No sample data")
        from correlation_engine import Engine
        with tempfile.TemporaryDirectory() as d:
            r=Engine(str(sd/"simulated_results.json"),str(sd/"radiation_results.json"),d).run()
            assert r["certification_assessment"]["overall_verdict"] in ["CERTIFICATION_READY","PASS","CONDITIONAL_PASS","MARGINAL","NOT_READY"]
if __name__=="__main__": pytest.main([__file__,"-v"])
