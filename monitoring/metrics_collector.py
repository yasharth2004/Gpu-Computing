"""Metrics collection and storage."""
import threading
import time
import sqlite3
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import json


@dataclass
class Metric:
    """Metric data point."""
    
    timestamp: datetime
    metric_type: str  # 'gpu', 'job', 'scheduler'
    metric_name: str
    value: float
    job_id: Optional[str] = None
    gpu_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'timestamp': self.timestamp.isoformat(),
            'metric_type': self.metric_type,
            'metric_name': self.metric_name,
            'value': self.value,
            'job_id': self.job_id,
            'gpu_id': self.gpu_id,
            'metadata': self.metadata,
        }


class MetricsCollector:
    """Collect and store metrics."""
    
    def __init__(self, db_path: str = "scheduler.db", retention_days: int = 30):
        """Initialize metrics collector.
        
        Args:
            db_path: Database path
            retention_days: Days to retain metrics
        """
        self.db_path = db_path
        self.retention_days = retention_days
        self._lock = threading.Lock()
        self._init_database()
    
    def _init_database(self) -> None:
        """Initialize database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    metric_type TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    job_id TEXT,
                    gpu_id INTEGER,
                    metadata TEXT
                )
            """)
            
            # Create indexes
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_metrics_timestamp 
                ON metrics(timestamp)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_metrics_type_name 
                ON metrics(metric_type, metric_name)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_metrics_job_id 
                ON metrics(job_id)
            """)
            
            conn.commit()
    
    def record_metric(self, metric: Metric) -> None:
        """Record a metric.
        
        Args:
            metric: Metric to record
        """
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO metrics 
                    (timestamp, metric_type, metric_name, value, job_id, gpu_id, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    metric.timestamp.isoformat(),
                    metric.metric_type,
                    metric.metric_name,
                    metric.value,
                    metric.job_id,
                    metric.gpu_id,
                    json.dumps(metric.metadata) if metric.metadata else None,
                ))
                conn.commit()
    
    def record_metrics(self, metrics: List[Metric]) -> None:
        """Record multiple metrics.
        
        Args:
            metrics: List of metrics
        """
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.executemany("""
                    INSERT INTO metrics 
                    (timestamp, metric_type, metric_name, value, job_id, gpu_id, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [
                    (
                        m.timestamp.isoformat(),
                        m.metric_type,
                        m.metric_name,
                        m.value,
                        m.job_id,
                        m.gpu_id,
                        json.dumps(m.metadata) if m.metadata else None,
                    )
                    for m in metrics
                ])
                conn.commit()
    
    def get_metrics(
        self,
        metric_type: Optional[str] = None,
        metric_name: Optional[str] = None,
        job_id: Optional[str] = None,
        gpu_id: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Query metrics.
        
        Args:
            metric_type: Filter by metric type
            metric_name: Filter by metric name
            job_id: Filter by job ID
            gpu_id: Filter by GPU ID
            start_time: Start time
            end_time: End time
            limit: Maximum number of results
            
        Returns:
            List of metrics
        """
        with self._lock:
            query = "SELECT * FROM metrics WHERE 1=1"
            params = []
            
            if metric_type:
                query += " AND metric_type = ?"
                params.append(metric_type)
            
            if metric_name:
                query += " AND metric_name = ?"
                params.append(metric_name)
            
            if job_id:
                query += " AND job_id = ?"
                params.append(job_id)
            
            if gpu_id is not None:
                query += " AND gpu_id = ?"
                params.append(gpu_id)
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time.isoformat())
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time.isoformat())
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                rows = cursor.fetchall()
                
                return [
                    {
                        'id': row['id'],
                        'timestamp': row['timestamp'],
                        'metric_type': row['metric_type'],
                        'metric_name': row['metric_name'],
                        'value': row['value'],
                        'job_id': row['job_id'],
                        'gpu_id': row['gpu_id'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else None,
                    }
                    for row in rows
                ]
    
    def get_aggregated_metrics(
        self,
        metric_type: str,
        metric_name: str,
        aggregation: str = 'avg',  # avg, sum, min, max, count
        interval: str = '1h',  # 1m, 5m, 1h, 1d
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Get aggregated metrics.
        
        Args:
            metric_type: Metric type
            metric_name: Metric name
            aggregation: Aggregation function
            interval: Time interval
            start_time: Start time
            end_time: End time
            
        Returns:
            List of aggregated metrics
        """
        # Convert interval to SQLite datetime function
        interval_map = {
            '1m': '%Y-%m-%d %H:%M',
            '5m': '%Y-%m-%d %H:%M',
            '1h': '%Y-%m-%d %H:00',
            '1d': '%Y-%m-%d',
        }
        
        time_format = interval_map.get(interval, '%Y-%m-%d %H:00')
        
        agg_func = {
            'avg': 'AVG',
            'sum': 'SUM',
            'min': 'MIN',
            'max': 'MAX',
            'count': 'COUNT',
        }.get(aggregation, 'AVG')
        
        with self._lock:
            query = f"""
                SELECT 
                    strftime('{time_format}', timestamp) as time_bucket,
                    {agg_func}(value) as value
                FROM metrics
                WHERE metric_type = ? AND metric_name = ?
            """
            params = [metric_type, metric_name]
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time.isoformat())
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time.isoformat())
            
            query += " GROUP BY time_bucket ORDER BY time_bucket"
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                rows = cursor.fetchall()
                
                return [
                    {
                        'timestamp': row['time_bucket'],
                        'value': row['value'],
                    }
                    for row in rows
                ]
    
    def cleanup_old_metrics(self) -> int:
        """Remove old metrics beyond retention period.
        
        Returns:
            Number of deleted metrics
        """
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "DELETE FROM metrics WHERE timestamp < ?",
                    (cutoff_date.isoformat(),)
                )
                deleted = cursor.rowcount
                conn.commit()
                return deleted
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics.
        
        Returns:
            Summary statistics
        """
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                # Total metrics
                cursor = conn.execute("SELECT COUNT(*) as count FROM metrics")
                total_metrics = cursor.fetchone()['count']
                
                # Metrics by type
                cursor = conn.execute("""
                    SELECT metric_type, COUNT(*) as count 
                    FROM metrics 
                    GROUP BY metric_type
                """)
                metrics_by_type = {row['metric_type']: row['count'] for row in cursor.fetchall()}
                
                # Latest metrics
                cursor = conn.execute("""
                    SELECT metric_type, metric_name, MAX(timestamp) as latest 
                    FROM metrics 
                    GROUP BY metric_type, metric_name
                """)
                latest_metrics = [
                    {
                        'metric_type': row['metric_type'],
                        'metric_name': row['metric_name'],
                        'latest': row['latest'],
                    }
                    for row in cursor.fetchall()
                ]
                
                return {
                    'total_metrics': total_metrics,
                    'metrics_by_type': metrics_by_type,
                    'latest_metrics': latest_metrics,
                }
