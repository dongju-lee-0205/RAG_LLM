import math
import pandas as pd
from db.database import engine
from chroma.config.constants import STATUS_SUCCESS, STATUS_FALLBACK
from db.crud_log_homepage import (
    get_overview_query, 
    get_overview_metrics_query, 
    get_overview_trend_query, 
    get_overview_count_query)
# ==============================================




# ==============================================
# 1. 데이터 포맷팅
# ==============================================
def get_formatted_overview_data(page=1, page_size=20):
    query = get_overview_query()
    offset = (page - 1) * page_size
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn, params={"limit": page_size, "offset": offset})
    
    if df.empty:
        return df

    def map_status(row):
        if not row['is_fallback']:
            return STATUS_SUCCESS
        else:
            return STATUS_FALLBACK
            
    df["status"] = df.apply(map_status, axis=1)
    df["time"] = pd.to_datetime(df["timestamp"]).dt.strftime('%Y-%m-%d %H:%M:%S')
    return df
# ==============================================




# ==============================================
# 2. 총 페이지 수 계산
# ==============================================
def get_overview_total_pages(page_size=20):
    query = get_overview_count_query()
    with engine.connect() as conn:
        total_count = conn.execute(query).scalar()
    
    if not total_count:
        return 1
    return max(1, math.ceil(total_count / page_size))
# ==============================================




# ==============================================
# 3. 상단 메트릭 데이터 가져오기
# ==============================================
def get_overview_metrics_data():
    query = get_overview_metrics_query()
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn)
    
    if df.empty:
        return 0, 0, 0.0
        
    row = df.iloc[0]
    total   = int(row['total_count'])   if pd.notna(row['total_count'])   else 0
    today   = int(row['today_count'])   if pd.notna(row['today_count'])   else 0
    success = int(row['success_count']) if pd.notna(row['success_count']) else 0
    
    success_rate = (success / total * 100) if total > 0 else 0.0
    return total, today, success_rate
# ==============================================




# ==============================================
# 4. 최근 30일 데이터 가져오기
# ==============================================
def get_overview_trend_data():
    query = get_overview_trend_query()
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn)
        
    today = pd.Timestamp.now().date()
    start_date = today - pd.Timedelta(days=29)
    date_range = pd.date_range(start=start_date, end=today).date
    
    if not df.empty:
        df['log_date'] = pd.to_datetime(df['log_date']).dt.date
        df.set_index('log_date', inplace=True)
        daily_counts = df['daily_count'].reindex(date_range, fill_value=0)
    else:
        daily_counts = pd.Series(0, index=date_range)
        
    chart_df = daily_counts.reset_index()
    chart_df.columns = ["date", "count"]
    
    return chart_df
# ==============================================


