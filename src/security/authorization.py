import logging
from src.tools.registry import ROLE_HIERARCHY

logger = logging.getLogger(__name__)

class AuthorizationManager:
    """Enforces role-based access control (RBAC) across system boundaries."""
    
    @staticmethod
    def is_authorized(user_role: str, required_role: str) -> bool:
        """Compare hierarchy weights to determine if user has sufficient authority."""
        user_weight = ROLE_HIERARCHY.get(user_role.lower(), 0)
        req_weight = ROLE_HIERARCHY.get(required_role.lower(), 0)
        
        allowed = user_weight >= req_weight
        if not allowed:
            logger.warning(f"Access Denied: Role '{user_role}' does not satisfy minimum required role '{required_role}'.")
            
        return allowed
