import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import statsmodels.api as sm
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
print("✅ 所有核心依赖导入成功！")
print(f"Streamlit: {st.__version__}")
print(f"Pandas: {pd.__version__}")
print(f"Plotly: {px.__version__ if hasattr(px, '__version__') else 'OK'}")
print(f"NumPy: {np.__version__}")
print(f"Scikit-learn: {__import__('sklearn').__version__}")
print(f"Statsmodels: {sm.__version__}")
print(f"SciPy: {stats.__version__ if hasattr(stats, '__version__') else 'OK'}")
utils.set_state(success=True, message="所有依赖验证通过")