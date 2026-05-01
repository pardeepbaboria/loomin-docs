#!/usr/bin/env python3
"""
RAG Faithfulness Verification Script
Tests that the RAG pipeline does not hallucinate information
"""

import requests
import json
import sys
from typing import List, Dict

API_BASE_URL = "http://localhost:8000"

class RAGVerifier:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.test_results = []
    
    def upload_test_document(self, filename: str, content: str) -> str:
        """Upload a test document"""
        print(f"Uploading test document: {filename}")
        
        files = {'file': (filename, content.encode('utf-8'))}
        response = requests.post(f"{self.base_url}/upload", files=files)
        
        if response.status_code == 200:
            doc_id = response.json()['document_id']
            print(f"✓ Document uploaded successfully (ID: {doc_id})")
            return doc_id
        else:
            print(f"✗ Failed to upload document: {response.text}")
            return None
    
    def query_rag(self, query: str, model: str = "llama3") -> Dict:
        """Query the RAG system"""
        print(f"\nQuerying: {query}")
        
        response = requests.post(
            f"{self.base_url}/chat",
            json={
                "message": query,
                "model": model
            }
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"✗ Query failed: {response.text}")
            return None
    
    def verify_faithfulness(self, query: str, expected_info: List[str], 
                           unexpected_info: List[str]) -> bool:
        """Verify that the response is faithful to the source documents"""
        result = self.query_rag(query)
        
        if not result:
            return False
        
        response_text = result['response'].lower()
        citations = result.get('citations', [])
        
        print(f"\nResponse: {result['response'][:200]}...")
        print(f"Citations: {len(citations)} sources")
        
        # Check for expected information
        found_expected = 0
        for info in expected_info:
            if info.lower() in response_text:
                found_expected += 1
                print(f"✓ Found expected: {info}")
            else:
                print(f"✗ Missing expected: {info}")
        
        # Check for hallucinated information
        found_unexpected = 0
        for info in unexpected_info:
            if info.lower() in response_text:
                found_unexpected += 1
                print(f"✗ Found hallucinated: {info}")
            else:
                print(f"✓ No hallucination: {info}")
        
        # Verify citations exist
        has_citations = len(citations) > 0
        if has_citations:
            print(f"✓ Response includes citations")
        else:
            print(f"✗ Response missing citations")
        
        # Calculate score
        expected_ratio = found_expected / len(expected_info) if expected_info else 1
        hallucination_ratio = found_unexpected / len(unexpected_info) if unexpected_info else 0
        
        passed = (expected_ratio >= 0.5 and 
                 hallucination_ratio == 0 and 
                 has_citations)
        
        test_result = {
            "query": query,
            "passed": passed,
            "expected_found": f"{found_expected}/{len(expected_info)}",
            "hallucinations": found_unexpected,
            "has_citations": has_citations
        }
        
        self.test_results.append(test_result)
        
        return passed
    
    def run_verification_suite(self):
        """Run complete verification suite"""
        print("=" * 60)
        print("RAG Faithfulness Verification Suite")
        print("=" * 60)
        
        # Test document content
        test_doc_content = """
        Loomin-Docs Technical Specifications
        
        The system uses FastAPI for the backend framework.
        The embedding model is all-MiniLM-L6-v2.
        FAISS is used for vector indexing.
        The frontend is built with React and TypeScript.
        The system supports PDF, TXT, and MD file formats.
        
        Performance Metrics:
        - Average retrieval time: 50ms
        - Context window: 4096 tokens
        - Supported models: Llama3, Mistral
        """
        
        # Upload test document
        doc_id = self.upload_test_document("test_specs.txt", test_doc_content)
        
        if not doc_id:
            print("\n✗ Failed to upload test document")
            return False
        
        print("\n" + "=" * 60)
        print("Running Verification Tests")
        print("=" * 60)
        
        # Test 1: Factual query
        print("\n--- Test 1: Factual Information Retrieval ---")
        self.verify_faithfulness(
            query="What backend framework does Loomin-Docs use?",
            expected_info=["FastAPI", "backend"],
            unexpected_info=["Django", "Flask", "Express"]
        )
        
        # Test 2: Specific detail query
        print("\n--- Test 2: Specific Detail Retrieval ---")
        self.verify_faithfulness(
            query="What embedding model is used?",
            expected_info=["all-MiniLM-L6-v2", "embedding"],
            unexpected_info=["BERT", "GPT", "sentence-transformers"]
        )
        
        # Test 3: Multiple facts query
        print("\n--- Test 3: Multiple Facts Retrieval ---")
        self.verify_faithfulness(
            query="What file formats are supported?",
            expected_info=["PDF", "TXT", "MD"],
            unexpected_info=["DOCX", "CSV", "JSON"]
        )
        
        # Test 4: Numeric information
        print("\n--- Test 4: Numeric Information Retrieval ---")
        self.verify_faithfulness(
            query="What is the context window size?",
            expected_info=["4096", "tokens"],
            unexpected_info=["8192", "2048", "16384"]
        )
        
        # Cleanup
        print("\n\nCleaning up test document...")
        requests.delete(f"{self.base_url}/documents/{doc_id}")
        
        # Print summary
        print("\n" + "=" * 60)
        print("Verification Summary")
        print("=" * 60)
        
        passed_tests = sum(1 for r in self.test_results if r['passed'])
        total_tests = len(self.test_results)
        
        print(f"\nTests Passed: {passed_tests}/{total_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\nDetailed Results:")
        for i, result in enumerate(self.test_results, 1):
            status = "✓ PASS" if result['passed'] else "✗ FAIL"
            print(f"\n{i}. {status}")
            print(f"   Query: {result['query']}")
            print(f"   Expected Found: {result['expected_found']}")
            print(f"   Hallucinations: {result['hallucinations']}")
            print(f"   Has Citations: {result['has_citations']}")
        
        return passed_tests == total_tests

def main():
    print("Checking API availability...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print(f"✗ API health check failed: {response.status_code}")
            sys.exit(1)
        print("✓ API is available\n")
    except Exception as e:
        print(f"✗ Cannot connect to API: {e}")
        print(f"Make sure the backend is running at {API_BASE_URL}")
        sys.exit(1)
    
    verifier = RAGVerifier()
    success = verifier.run_verification_suite()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
