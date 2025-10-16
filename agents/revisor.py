"""Revisor agent for report revision."""

from typing import Dict, Any


class RevisorAgent:
    """Agent responsible for coordinating revisions."""
    
    async def coordinate_revision(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinate revision process.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with revision coordination
        """
        revision_count = state.get("revision_count", 0)
        
        print(f"🔧 Coordinating revision {revision_count + 1}...")
        
        return {
            "revision_count": revision_count + 1,
            "next_action": "writer",  # Send back to writer with feedback
            "messages": [],
        }


# Global revisor instance
revisor_agent = RevisorAgent()