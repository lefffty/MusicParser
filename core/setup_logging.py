import json
import logging
from datetime import datetime, timezone


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, str | datetime] = {
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
            "datetime": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
        }

        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False)



def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = JSONFormatter()

    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    handler.setLevel(logging.INFO)

    logger.addHandler(handler)
