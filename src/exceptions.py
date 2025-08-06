from fastapi import HTTPException, status


class BaseAppException(Exception):
    pass


def http_401_unauthorized(detail: str = "Unauthorized"):
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


def http_404_not_found(detail: str = "Not found"):
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def http_400_bad_request(detail: str = "Bad request"):
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)