# utils/memory.py
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class ConversationMemory:
    """Simple memory system to maintain context across agent interactions"""
    
    def __init__(self):
        self.messages: Dict[str, Any] = {}
        self.conversation_history: List[Dict[str, Any]] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def add_message(self, key: str, content: Any) -> None:
        """
        Add a message to memory
        
        Args:
            key: Identifier for the message
            content: Content to store
        """
        timestamp = datetime.now().isoformat()
        
        message = {
            "key": key,
            "content": content,
            "timestamp": timestamp
        }
        
        self.messages[key] = content
        self.conversation_history.append(message)
    
    def get_message(self, key: str) -> Optional[Any]:
        """
        Retrieve a message from memory
        
        Args:
            key: Identifier for the message
            
        Returns:
            Content if found, None otherwise
        """
        return self.messages.get(key)
    
    def get_all_messages(self) -> Dict[str, Any]:
        """Get all messages in memory"""
        return self.messages.copy()
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get full conversation history with timestamps"""
        return self.conversation_history.copy()
    
    def update_message(self, key: str, content: Any) -> None:
        """
        Update an existing message
        
        Args:
            key: Identifier for the message
            content: New content
        """
        if key in self.messages:
            self.add_message(f"{key}_updated", content)
        else:
            self.add_message(key, content)
    
    def delete_message(self, key: str) -> bool:
        """
        Delete a message from memory
        
        Args:
            key: Identifier for the message
            
        Returns:
            bool: True if deleted, False if not found
        """
        if key in self.messages:
            del self.messages[key]
            return True
        return False
    
    def clear_memory(self) -> None:
        """Clear all memory"""
        self.messages.clear()
        self.conversation_history.clear()
    
    def get_context_summary(self) -> str:
        """
        Generate a summary of current context for agents
        
        Returns:
            str: Formatted context summary
        """
        summary_parts = []
        
        if "resume_text" in self.messages:
            summary_parts.append("Resume uploaded and processed")
        
        if "job_description" in self.messages:
            summary_parts.append("Job description provided")
        
        if "extracted_resume" in self.messages:
            summary_parts.append("Resume information extracted")
        
        if "jd_match" in self.messages:
            summary_parts.append("Job match analysis completed")
        
        if "questions" in self.messages:
            summary_parts.append("Interview questions generated")
        
        if not summary_parts:
            return "No context available"
        
        return "Current context: " + ", ".join(summary_parts)
    
    def export_memory(self) -> str:
        """
        Export memory as JSON string
        
        Returns:
            str: JSON representation of memory
        """
        export_data = {
            "session_id": self.session_id,
            "messages": self.messages,
            "conversation_history": self.conversation_history,
            "export_timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(export_data, indent=2, default=str)
    
    def import_memory(self, json_data: str) -> bool:
        """
        Import memory from JSON string
        
        Args:
            json_data: JSON string to import
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            data = json.loads(json_data)
            
            self.session_id = data.get("session_id", self.session_id)
            self.messages = data.get("messages", {})
            self.conversation_history = data.get("conversation_history", [])
            
            return True
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error importing memory: {e}")
            return False
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """
        Get statistics about current memory usage
        
        Returns:
            dict: Memory statistics
        """
        return {
            "session_id": self.session_id,
            "total_messages": len(self.messages),
            "conversation_length": len(self.conversation_history),
            "memory_keys": list(self.messages.keys()),
            "last_update": self.conversation_history[-1]["timestamp"] if self.conversation_history else None
        }

# Enhanced memory class with search capabilities
class EnhancedMemory(ConversationMemory):
    """Enhanced memory with search and filtering capabilities"""
    
    def search_messages(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for messages containing specific text
        
        Args:
            query: Search query
            
        Returns:
            list: List of matching messages
        """
        query_lower = query.lower()
        matching_messages = []
        
        for message in self.conversation_history:
            content_str = str(message["content"]).lower()
            if query_lower in content_str or query_lower in message["key"].lower():
                matching_messages.append(message)
        
        return matching_messages
    
    def get_messages_by_timeframe(self, hours_back: int = 1) -> List[Dict[str, Any]]:
        """
        Get messages from a specific timeframe
        
        Args:
            hours_back: Number of hours to look back
            
        Returns:
            list: Messages from timeframe
        """
        from datetime import timedelta
        
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        recent_messages = []
        
        for message in self.conversation_history:
            message_time = datetime.fromisoformat(message["timestamp"])
            if message_time >= cutoff_time:
                recent_messages.append(message)
        
        return recent_messages

# Test function
def test_memory():
    """Test the memory system"""
    memory = ConversationMemory()
    
    # Test basic operations
    memory.add_message("test_key", "test_content")
    assert memory.get_message("test_key") == "test_content"
    
    # Test context summary
    memory.add_message("resume_text", "Sample resume")
    memory.add_message("job_description", "Sample JD")
    
    context = memory.get_context_summary()
    print(f"Context summary: {context}")
    
    # Test export
    exported = memory.export_memory()
    print("Memory export successful")
    
    print("Memory system tests passed!")

if __name__ == "__main__":
    test_memory()