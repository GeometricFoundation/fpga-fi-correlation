#!/usr/bin/env python3
"""Statistical Analysis for Golden-Run Correlation"""
import numpy as np;from scipy import stats

def pearson_correlation(x,y): r,p=stats.pearsonr(x,y);return float(r),float(p)
def spearman_correlation(x,y): r,p=stats.spearmanr(x,y);return float(r),float(p)
def kendall_tau(x,y): t,p=stats.kendalltau(x,y);return float(t),float(p)
def mean_absolute_error(x,y): return float(np.mean(np.abs(x-y)))
def root_mean_square_error(x,y): return float(np.sqrt(np.mean((x-y)**2)))
def confidence_interval_95(d):
    n=len(d)
    if n<2: return {"mean":float(np.mean(d)),"lower":float(np.nan),"upper":float(np.nan)}
    m=float(np.mean(d));se=float(stats.sem(d));ci=stats.t.interval(0.95,df=n-1,loc=m,scale=se)
    return {"mean":m,"lower":float(ci[0]),"upper":float(ci[1])}
def bland_altman_analysis(x,y):
    d=x-y;md=float(np.mean(d));sd=float(np.std(d,ddof=1));u=md+1.96*sd;l=md-1.96*sd
    w=np.sum((d>=l)&(d<=u));wp=w/len(d)*100 if len(d)>0 else 0
    return {"mean_diff":md,"std_diff":sd,"upper_loa":u,"lower_loa":l,"within_loa_pct":wp}
def regression_analysis(x,y):
    s,i,r,p,se=stats.linregress(x,y);return {"slope":float(s),"intercept":float(i),"r_squared":float(r**2),"p_value":float(p),"std_err":float(se)}
def kolmogorov_smirnov_test(x,y): s,p=stats.ks_2samp(x,y);return float(s),float(p)
def cohens_d_effect_size(x,y):
    nx,ny=len(x),len(y);ps=np.sqrt(((nx-1)*np.std(x,ddof=1)**2+(ny-1)*np.std(y,ddof=1)**2)/(nx+ny-2))
    return float((np.mean(x)-np.mean(y))/ps) if ps>0 else 0.0
def fisher_exact_test_detection_agreement(sim,rad):
    th=99.5;sp=sim>=th;rp=rad>=th;bp=int(np.sum(sp&rp));so=int(np.sum(sp&~rp));ro=int(np.sum(~sp&rp));bf=int(np.sum(~sp&~rp))
    try: or_,p=stats.fisher_exact([[bp,so],[ro,bf]]);or_=round(or_,4);p=round(p,6)
    except: or_=None;p=None
    return {"contingency":{"both_pass":bp,"sim_only":so,"rad_only":ro,"both_fail":bf},"odds_ratio":or_,"p_value":p,"agreement_rate":round((bp+bf)/max(len(sim),1)*100,2)}
