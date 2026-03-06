# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

from core.settings import settings

def get_version() -> str:
    return str(settings.APP_VERSION)
