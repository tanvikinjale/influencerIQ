from pyspark.sql import SparkSession

class SparkConfig:
    """Centralized Spark configuration"""
    
    @staticmethod
    def create_session(app_name="YouTubeAnalysis"):
        return SparkSession.builder \
            .appName(app_name) \
            .master("local[*]")  # Use all CPU cores \
            .config("spark.executor.memory", "4g") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.cores", "4") \
            .config("spark.default.parallelism", "8") \
            .config("spark.sql.shuffle.partitions", "8") \
            .config("spark.executor.memoryOverhead", "512m") \
            .config("spark.network.timeout", "600s") \
            .config("spark.executor.heartbeatInterval", "60s") \
            .getOrCreate()
    
    @staticmethod
    def optimize_for_ml():
        """Additional configs for ML workloads"""
        return {
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.kryoserializer.buffer.max": "512m",
            "spark.python.worker.memory": "2g"
        }