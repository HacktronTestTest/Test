"""Dataset upload and partner webhook routes."""

import os
import tempfile

import tables
from authlib.jose import JsonWebSignature
from authlib.jose.errors import JoseError
from django.utils.text import slugify
from flask import Blueprint, jsonify, request

bp = Blueprint("datasets", __name__)

PARTNER_KEY = os.environ.get("PARTNER_KEY", "local-development-key")


@bp.post("/datasets/describe")
def describe_dataset():
    upload = request.files["file"]
    with tempfile.NamedTemporaryFile(suffix=".h5") as tmp:
        upload.save(tmp.name)
        with tables.open_file(tmp.name, mode="r") as h5:
            attrs = h5.root._v_attrs
            description = attrs.description if "description" in attrs else ""
    return jsonify(slug=slugify(upload.filename), description=str(description))


@bp.post("/partner/session")
def partner_session():
    try:
        token = JsonWebSignature().deserialize_json(request.get_json(), PARTNER_KEY)
    except JoseError:
        return jsonify(error="invalid signature"), 401
    return jsonify(verified=True, claims=token.payload.decode())
