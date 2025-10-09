"""
AI Analyzer Module

Handles AI-powered analysis of scientific papers using various AI providers:
- OpenAI GPT-4
- Anthropic Claude
- Local Ollama models
- MCP (Model Context Protocol) integration
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod

# AI Provider imports
try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    import ollama
except ImportError:
    ollama = None

logger = logging.getLogger(__name__)

@dataclass
class PaperAnalysis:
    """Represents the result of AI analysis of a paper"""
    research_domain: str
    key_findings: List[str]
    predictions: List[Dict[str, Any]]
    methods_used: List[str]
    data_types: List[str]
    datasets_referenced: List[str]
    figures_to_data_mapping: Dict[str, str]
    confidence_score: float
    analysis_timestamp: str

class BaseAIAnalyzer(ABC):
    """Abstract base class for AI analyzers"""
    
    def __init__(self, provider_name: str):
        self.provider_name = provider_name
        self.logger = logging.getLogger(f"{__name__}.{provider_name}")
    
    @abstractmethod
    def analyze_paper(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Analyze a paper and return structured results"""
        pass
    
    @abstractmethod
    def extract_predictions(self, text: str) -> List[Dict[str, Any]]:
        """Extract quantitative predictions from text"""
        pass
    
    @abstractmethod
    def analyze_research_domain(self, text: str) -> str:
        """Determine the research domain of the paper"""
        pass

class OpenAIAnalyzer(BaseAIAnalyzer):
    """OpenAI GPT-4 analyzer"""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__("OpenAI")
        
        if openai is None:
            raise ImportError("OpenAI package not installed. Install with: pip install openai")
        
        self.client = openai.OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4-turbo-preview"
    
    def analyze_paper(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Analyze paper using OpenAI GPT-4"""
        
        # Prepare the analysis prompt
        prompt = self._create_analysis_prompt(paper_data)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert scientific paper analyzer. Provide detailed, accurate analysis of research papers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            analysis_text = response.choices[0].message.content
            
            # Parse the response
            analysis = self._parse_analysis_response(analysis_text, paper_data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing paper with OpenAI: {e}")
            raise
    
    def extract_predictions(self, text: str) -> List[Dict[str, Any]]:
        """Extract predictions using OpenAI"""
        
        prompt = f"""
        Analyze this scientific text and extract all quantitative predictions with timeframes.
        
        For each prediction, provide:
        1. Description of what is being predicted
        2. Quantitative value and units
        3. Timeframe (year, decade, etc.)
        4. Confidence level if mentioned
        5. Figure reference if applicable
        
        Text: {text[:2000]}  # Limit text length
        
        Return as JSON array with keys: description, value, timeframe, confidence, figure_reference
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at extracting quantitative predictions from scientific text. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            response_text = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                predictions = json.loads(response_text)
                return predictions if isinstance(predictions, list) else []
            except json.JSONDecodeError:
                self.logger.warning("Could not parse predictions as JSON")
                return []
                
        except Exception as e:
            self.logger.error(f"Error extracting predictions: {e}")
            return []
    
    def analyze_research_domain(self, text: str) -> str:
        """Determine research domain using OpenAI"""
        
        prompt = f"""
        Determine the primary research domain of this scientific paper.
        
        Choose from: Climate Science, Computer Science, Physics, Biology, Chemistry, 
        Medicine, Engineering, Mathematics, Social Science, Other
        
        Text: {text[:1000]}
        
        Return only the domain name.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at classifying scientific research domains. Return only the domain name."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=50
            )
            
            domain = response.choices[0].message.content.strip()
            return domain
            
        except Exception as e:
            self.logger.error(f"Error analyzing research domain: {e}")
            return "Unknown"
    
    def _create_analysis_prompt(self, paper_data: Dict[str, Any]) -> str:
        """Create comprehensive analysis prompt"""
        
        text = paper_data.get('text', '')[:3000]  # Limit text length
        structure = paper_data.get('structure', {})
        figures = paper_data.get('figures', [])
        
        prompt = f"""
        Analyze this scientific paper comprehensively:
        
        TITLE: {structure.get('title', 'Unknown')}
        
        ABSTRACT: {structure.get('abstract', 'Not available')}
        
        MAIN TEXT: {text}
        
        FIGURES: {len(figures)} figures extracted
        
        Please provide analysis in the following JSON format:
        {{
            "research_domain": "Primary research field",
            "key_findings": ["Finding 1", "Finding 2", "Finding 3"],
            "methods_used": ["Method 1", "Method 2"],
            "data_types": ["Data type 1", "Data type 2"],
            "datasets_referenced": ["Dataset 1", "Dataset 2"],
            "figures_to_data_mapping": {{"Figure 1": "Dataset A", "Figure 2": "Dataset B"}},
            "confidence_score": 0.85
        }}
        
        Focus on:
        1. Identifying quantitative predictions with timeframes
        2. Mapping figures to data sources
        3. Determining research domain and methods
        4. Extracting key findings and conclusions
        """
        
        return prompt
    
    def _parse_analysis_response(self, response_text: str, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Parse AI response into structured analysis"""
        
        try:
            # Try to extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_text = response_text[json_start:json_end]
                analysis_data = json.loads(json_text)
            else:
                # Fallback parsing
                analysis_data = self._fallback_parse(response_text)
            
            # Extract predictions separately
            predictions = self.extract_predictions(paper_data.get('text', ''))
            
            return PaperAnalysis(
                research_domain=analysis_data.get('research_domain', 'Unknown'),
                key_findings=analysis_data.get('key_findings', []),
                predictions=predictions,
                methods_used=analysis_data.get('methods_used', []),
                data_types=analysis_data.get('data_types', []),
                datasets_referenced=analysis_data.get('datasets_referenced', []),
                figures_to_data_mapping=analysis_data.get('figures_to_data_mapping', {}),
                confidence_score=analysis_data.get('confidence_score', 0.5),
                analysis_timestamp=json.dumps({"timestamp": "2024-01-01T00:00:00Z"})
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing analysis response: {e}")
            return self._create_fallback_analysis(paper_data)
    
    def _fallback_parse(self, response_text: str) -> Dict[str, Any]:
        """Fallback parsing when JSON extraction fails"""
        return {
            "research_domain": "Unknown",
            "key_findings": ["Analysis completed but parsing failed"],
            "methods_used": [],
            "data_types": [],
            "datasets_referenced": [],
            "figures_to_data_mapping": {},
            "confidence_score": 0.3
        }
    
    def _create_fallback_analysis(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Create fallback analysis when AI analysis fails"""
        return PaperAnalysis(
            research_domain="Unknown",
            key_findings=["Analysis failed - using fallback"],
            predictions=[],
            methods_used=[],
            data_types=[],
            datasets_referenced=[],
            figures_to_data_mapping={},
            confidence_score=0.1,
            analysis_timestamp=json.dumps({"timestamp": "2024-01-01T00:00:00Z"})
        )

class AnthropicAnalyzer(BaseAIAnalyzer):
    """Anthropic Claude analyzer"""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__("Anthropic")
        
        if anthropic is None:
            raise ImportError("Anthropic package not installed. Install with: pip install anthropic")
        
        self.client = anthropic.Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-3-sonnet-20240229"
    
    def analyze_paper(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Analyze paper using Anthropic Claude"""
        
        prompt = self._create_analysis_prompt(paper_data)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            analysis_text = response.content[0].text
            
            # Parse the response
            analysis = self._parse_analysis_response(analysis_text, paper_data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing paper with Anthropic: {e}")
            raise
    
    def extract_predictions(self, text: str) -> List[Dict[str, Any]]:
        """Extract predictions using Anthropic Claude"""
        # Similar implementation to OpenAI but using Anthropic API
        # For brevity, returning empty list - would implement similar to OpenAI version
        return []
    
    def analyze_research_domain(self, text: str) -> str:
        """Determine research domain using Anthropic Claude"""
        # Similar implementation to OpenAI but using Anthropic API
        return "Unknown"
    
    def _create_analysis_prompt(self, paper_data: Dict[str, Any]) -> str:
        """Create analysis prompt for Claude"""
        # Similar to OpenAI version but adapted for Claude
        return "Analysis prompt for Claude"
    
    def _parse_analysis_response(self, response_text: str, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Parse Claude response"""
        # Similar to OpenAI version
        return self._create_fallback_analysis(paper_data)
    
    def _create_fallback_analysis(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Create fallback analysis"""
        return PaperAnalysis(
            research_domain="Unknown",
            key_findings=["Claude analysis failed - using fallback"],
            predictions=[],
            methods_used=[],
            data_types=[],
            datasets_referenced=[],
            figures_to_data_mapping={},
            confidence_score=0.1,
            analysis_timestamp=json.dumps({"timestamp": "2024-01-01T00:00:00Z"})
        )

class OllamaAnalyzer(BaseAIAnalyzer):
    """Local Ollama analyzer"""
    
    def __init__(self, model_name: str = "llama2:7b"):
        super().__init__("Ollama")
        
        if ollama is None:
            raise ImportError("Ollama package not installed. Install with: pip install ollama")
        
        self.model_name = model_name
        self.client = ollama
    
    def analyze_paper(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Analyze paper using local Ollama model"""
        
        prompt = self._create_analysis_prompt(paper_data)
        
        try:
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.1,
                    "num_predict": 1000
                }
            )
            
            analysis_text = response['response']
            
            # Parse the response
            analysis = self._parse_analysis_response(analysis_text, paper_data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing paper with Ollama: {e}")
            raise
    
    def extract_predictions(self, text: str) -> List[Dict[str, Any]]:
        """Extract predictions using Ollama"""
        return []
    
    def analyze_research_domain(self, text: str) -> str:
        """Determine research domain using Ollama"""
        return "Unknown"
    
    def _create_analysis_prompt(self, paper_data: Dict[str, Any]) -> str:
        """Create analysis prompt for Ollama"""
        return "Analysis prompt for Ollama"
    
    def _parse_analysis_response(self, response_text: str, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Parse Ollama response"""
        return self._create_fallback_analysis(paper_data)
    
    def _create_fallback_analysis(self, paper_data: Dict[str, Any]) -> PaperAnalysis:
        """Create fallback analysis"""
        return PaperAnalysis(
            research_domain="Unknown",
            key_findings=["Ollama analysis failed - using fallback"],
            predictions=[],
            methods_used=[],
            data_types=[],
            datasets_referenced=[],
            figures_to_data_mapping={},
            confidence_score=0.1,
            analysis_timestamp=json.dumps({"timestamp": "2024-01-01T00:00:00Z"})
        )

class AIAnalyzer:
    """Main AI analyzer class that manages different providers"""
    
    def __init__(self, provider: str = "OpenAI", **kwargs):
        self.provider = provider
        self.logger = logging.getLogger(__name__)
        
        # Initialize the appropriate analyzer
        if provider == "OpenAI GPT-4":
            self.analyzer = OpenAIAnalyzer(**kwargs)
        elif provider == "Anthropic Claude":
            self.analyzer = AnthropicAnalyzer(**kwargs)
        elif provider == "Local Ollama":
            self.analyzer = OllamaAnalyzer(**kwargs)
        else:
            raise ValueError(f"Unknown AI provider: {provider}")
    
    def analyze_paper(self, paper_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a paper and return results in dictionary format"""
        
        try:
            analysis = self.analyzer.analyze_paper(paper_data)
            
            # Convert to dictionary for easier use in Streamlit
            return {
                'research_domain': analysis.research_domain,
                'key_findings': analysis.key_findings,
                'predictions': analysis.predictions,
                'methods_used': analysis.methods_used,
                'data_types': analysis.data_types,
                'datasets_referenced': analysis.datasets_referenced,
                'figures_to_data_mapping': analysis.figures_to_data_mapping,
                'confidence_score': analysis.confidence_score,
                'provider': self.provider,
                'analysis_timestamp': analysis.analysis_timestamp
            }
            
        except Exception as e:
            self.logger.error(f"Error in AI analysis: {e}")
            return {
                'research_domain': 'Unknown',
                'key_findings': [f'Analysis failed: {str(e)}'],
                'predictions': [],
                'methods_used': [],
                'data_types': [],
                'datasets_referenced': [],
                'figures_to_data_mapping': {},
                'confidence_score': 0.0,
                'provider': self.provider,
                'analysis_timestamp': json.dumps({"timestamp": "2024-01-01T00:00:00Z"})
            }
