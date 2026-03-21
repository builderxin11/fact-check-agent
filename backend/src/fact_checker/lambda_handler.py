from mangum import Mangum

from fact_checker.main import app

handler = Mangum(app, lifespan="off")
