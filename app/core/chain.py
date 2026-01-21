"""
LangChain Classification Chain
Handles LLM initialization and chain creation using LCEL.
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.config import get_settings, get_intents_list, get_entity_types_list
from app.models.schemas import IntentAndEntities
from app.core.prompts import SYSTEM_PROMPT, USER_PROMPT


class ClassificationChain:
    """
    Manages the LangChain classification chain.
    Provides methods to classify user messages.
    """
    
    def __init__(self):
        self._chain = None
        self._is_initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize the classification chain.
        Returns True if successful, False otherwise.
        """
        settings = get_settings()
        
        if not settings.groq_api_key:
            print("⚠️ GROQ_API_KEY not set. Classification will not work.")
            return False
        
        try:
            # Initialize LLM (Groq)
            llm = ChatGroq(
                model=settings.llm_model,
                api_key=settings.groq_api_key,
                temperature=settings.llm_temperature,
            )
            
            # Bind structured output
            structured_llm = llm.with_structured_output(IntentAndEntities)
            
            # Create prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", SYSTEM_PROMPT),
                ("human", USER_PROMPT),
            ])
            
            # Create chain using LCEL
            self._chain = prompt | structured_llm
            self._is_initialized = True
            
            print("✅ Classification chain initialized successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize chain: {e}")
            return False
    
    @property
    def is_ready(self) -> bool:
        """Check if the chain is ready to use."""
        return self._is_initialized and self._chain is not None
    
    def classify(self, user_input: str) -> IntentAndEntities:
        """
        Classify user input and extract entities.
        
        Args:
            user_input: The user message to classify
            
        Returns:
            IntentAndEntities object with classification results
            
        Raises:
            RuntimeError: If chain is not initialized
        """
        if not self.is_ready:
            raise RuntimeError("Classification chain is not initialized")
        
        # Prepare input variables
        result: IntentAndEntities = self._chain.invoke({
            "user_input": user_input,
        })
        
        # Add original text
        result.original_text = user_input
        
        return result
    
    async def aclassify(self, user_input: str) -> IntentAndEntities:
        """
        Async version of classify.
        
        Args:
            user_input: The user message to classify
            
        Returns:
            IntentAndEntities object with classification results
        """
        if not self.is_ready:
            raise RuntimeError("Classification chain is not initialized")
        
        # Prepare input variables
        result: IntentAndEntities = await self._chain.ainvoke({
            "user_input": user_input,
        })
        
        # Add original text
        result.original_text = user_input
        
        return result


# Singleton instance
classification_chain = ClassificationChain()
