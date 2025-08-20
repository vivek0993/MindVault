import requests
import sys
import json
import io
from datetime import datetime
import time

class MindVaultAPITester:
    def __init__(self, base_url="https://mindvault-13.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_memory_ids = []

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {}
        
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files, headers=headers)
                else:
                    headers['Content-Type'] = 'application/json'
                    response = requests.post(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and 'id' in response_data:
                        self.created_memory_ids.append(response_data['id'])
                        print(f"   Created memory ID: {response_data['id']}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test("Root Endpoint", "GET", "", 200)

    def test_create_text_memory(self):
        """Test creating a text-based memory/note"""
        test_data = {
            "title": "Test Note for API Testing",
            "content": "This is a test note created during API testing. It contains some sample content to test the AI summary generation and search functionality.",
            "content_type": "text",
            "tags": ["test", "api"]
        }
        return self.run_test("Create Text Memory", "POST", "memories", 200, data=test_data)

    def test_upload_text_file(self):
        """Test uploading a text file"""
        # Create a sample text file
        text_content = "This is a sample text document for testing the MindVault upload functionality. It contains information about artificial intelligence, machine learning, and natural language processing."
        text_file = io.BytesIO(text_content.encode('utf-8'))
        
        files = {'file': ('test_document.txt', text_file, 'text/plain')}
        data = {'title': 'Test Text Document Upload'}
        
        return self.run_test("Upload Text File", "POST", "upload", 200, data=data, files=files)

    def test_get_all_memories(self):
        """Test retrieving all memories"""
        success, response = self.run_test("Get All Memories", "GET", "memories", 200)
        if success and isinstance(response, list):
            print(f"   Found {len(response)} memories")
            return True, response
        return False, {}

    def test_ai_search(self):
        """Test AI-powered search functionality"""
        search_data = {
            "query": "artificial intelligence and machine learning",
            "limit": 5
        }
        success, response = self.run_test("AI Search", "POST", "search", 200, data=search_data)
        if success:
            print(f"   Search returned {len(response)} results")
        return success, response

    def test_ai_chat(self):
        """Test AI chat functionality"""
        chat_data = {
            "message": "What do you know about artificial intelligence from my memories?"
        }
        success, response = self.run_test("AI Chat", "POST", "chat", 200, data=chat_data)
        if success and 'response' in response:
            print(f"   AI Response: {response['response'][:100]}...")
            if 'sources' in response:
                print(f"   Sources found: {len(response['sources'])}")
        return success, response

    def test_delete_memory(self):
        """Test deleting a memory"""
        if not self.created_memory_ids:
            print("⚠️  No memories to delete - skipping delete test")
            return True, {}
        
        memory_id = self.created_memory_ids[0]
        return self.run_test("Delete Memory", "DELETE", f"memories/{memory_id}", 200)

    def test_search_with_empty_query(self):
        """Test search with empty query"""
        search_data = {
            "query": "",
            "limit": 5
        }
        return self.run_test("Search Empty Query", "POST", "search", 200, data=search_data)

    def test_chat_with_specific_context(self):
        """Test chat with specific memory context"""
        if not self.created_memory_ids:
            print("⚠️  No memories for context - skipping context chat test")
            return True, {}
            
        chat_data = {
            "message": "Tell me about this specific memory",
            "context_memory_ids": [self.created_memory_ids[-1]] if self.created_memory_ids else []
        }
        return self.run_test("Chat with Context", "POST", "chat", 200, data=chat_data)

def main():
    print("🚀 Starting MindVault API Tests")
    print("=" * 50)
    
    tester = MindVaultAPITester()
    
    # Test sequence
    tests = [
        ("Root Endpoint", tester.test_root_endpoint),
        ("Create Text Memory", tester.test_create_text_memory),
        ("Upload Text File", tester.test_upload_text_file),
        ("Get All Memories", tester.test_get_all_memories),
        ("AI Search", tester.test_ai_search),
        ("AI Chat", tester.test_ai_chat),
        ("Chat with Context", tester.test_chat_with_specific_context),
        ("Delete Memory", tester.test_delete_memory),
        ("Search Empty Query", tester.test_search_with_empty_query),
    ]
    
    # Add delays between AI operations to allow processing
    ai_operations = ["AI Search", "AI Chat", "Chat with Context"]
    
    for test_name, test_func in tests:
        try:
            test_func()
            # Add delay after AI operations
            if test_name in ai_operations:
                print("   ⏳ Waiting for AI processing...")
                time.sleep(3)
        except Exception as e:
            print(f"❌ Test '{test_name}' failed with exception: {str(e)}")
    
    # Print final results
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS")
    print("=" * 50)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.created_memory_ids:
        print(f"\nCreated Memory IDs: {tester.created_memory_ids}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())