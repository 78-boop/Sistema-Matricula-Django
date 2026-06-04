import logging

from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """Custom DRF exception handler that properly surfaces database and
    validation errors instead of returning opaque 500 responses."""

    response = exception_handler(exc, context)

    if response is not None:
        response.data['status_code'] = response.status_code
        return response

    # Handle IntegrityError (e.g. unique constraint violations)
    if isinstance(exc, IntegrityError):
        error_message = str(exc)
        logger.warning(
            "IntegrityError in %s: %s",
            context['view'].__class__.__name__,
            error_message,
        )
        if 'unique' in error_message.lower() or 'duplicate' in error_message.lower():
            return Response(
                {
                    'detail': 'A record with these values already exists.',
                    'error_type': 'integrity_error',
                    'status_code': status.HTTP_409_CONFLICT,
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(
            {
                'detail': 'A database constraint was violated.',
                'error_type': 'integrity_error',
                'status_code': status.HTTP_400_BAD_REQUEST,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Log unexpected errors so they are never silently swallowed
    logger.exception(
        "Unhandled exception in %s: %s",
        context['view'].__class__.__name__,
        exc,
    )
    return Response(
        {
            'detail': 'An unexpected server error occurred.',
            'error_type': 'server_error',
            'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
