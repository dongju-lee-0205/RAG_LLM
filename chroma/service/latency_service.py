import pandas as pd
from db.database import engine
from db.crud_log_homepage import get_recent_latency_query, get_latency_metrics_query
# ==============================================




# ==============================================
# 1. 상단 KPI 메트릭 데이터 가져오기
# ==============================================
def get_latency_metrics_data():
    query = get_latency_metrics_query()
    with engine.connect() as conn:
        row = conn.execute(query).fetchone()
    
    if not row:
        return 0.0, 0.0, 0
    
    avg_lat   = float(row.avg_latency)        if row.avg_latency        else 0.0
    p95_lat   = float(row.p95_latency)        if row.p95_latency        else 0.0
    over_rate = float(row.over_threshold_rate) if row.over_threshold_rate else 0.0
    return avg_lat, p95_lat, over_rate
# ==============================================




# ==============================================
# 2. 누적 차트용 데이터 가져오기
# ==============================================
def get_latency_log_data(limit: int = 40) -> pd.DataFrame:
    query = get_recent_latency_query()
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn, params={"limit": limit})
    
    if df.empty:
        return df
    
    df = df.sort_values('id', ascending=True).reset_index(drop=True)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    return df
# ==============================================