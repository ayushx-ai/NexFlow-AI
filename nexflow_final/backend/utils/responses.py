"""Consistent JSON envelope: {success, data?, message?, error?}."""
from flask import jsonify


def ok(data=None, status=200, message=None):
    body = {"success": True}
    if data is not None:
        body["data"] = data
    if message:
        body["message"] = message
    return jsonify(body), status


def fail(error, status=400, details=None):
    body = {"success": False, "error": error}
    if details:
        body["details"] = details
    return jsonify(body), status
