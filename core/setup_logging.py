import json
import logging
from datetime import datetime, timezone

_LOG_RECORD_BUILTIN_ATTRS = {
    "args", "asctime", "created", "exc_info", "exc_text", "filename",
    "funcName", "levelname", "levelno", "lineno", "module", "msecs",
    "message", "msg", "name", "pathname", "process", "processName",
    "relativeCreated", "stack_info", "thread", "threadName",
}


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

        for attr, value in record.__dict__.items():
            if attr not in _LOG_RECORD_BUILTIN_ATTRS and attr not in payload:
                payload[attr] = value

        return json.dumps(payload, ensure_ascii=False)


def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = JSONFormatter()

    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    handler.setLevel(logging.INFO)

    logger.addHandler(handler)
