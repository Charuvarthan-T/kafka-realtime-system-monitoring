from databases import Database
DATABASE_URL = "postgresql://tsdb_user:tsdb_pass@localhost:5432/metricsdb"
database = Database(DATABASE_URL)
