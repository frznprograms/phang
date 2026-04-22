from loguru import logger

from src.pipeline.pipeline import Pipeline


if __name__ == "__main__":
    logger.remove()
    logger.add(lambda msg: print(msg, end=""), level="DEBUG")
    p = Pipeline.build()
    p.run()