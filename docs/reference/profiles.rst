Profiles reference
==================

API class
---------

.. autoclass:: gravify.ProfileAPI
    :members:
    :special-members: __init__

Data models
-----------

.. automodule:: gravify.profiles.models
    :members:

Profile errors
--------------

The following errors inherit from :class:`httpx.HTTPStatusError` and retain
the original request and response. Other HTTP errors propagate unchanged.

.. automodule:: gravify.profiles.errors
    :members:
