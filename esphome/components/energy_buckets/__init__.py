"""Makes energy_buckets.h available to the lambdas of the single-file release.

The modular configuration includes the header directly and does not need this component.
"""
import esphome.config_validation as cv

CONFIG_SCHEMA = cv.Schema({})


async def to_code(config):
    pass
