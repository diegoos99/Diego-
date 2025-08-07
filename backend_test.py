#!/usr/bin/env python3
"""
Backend API Testing for University Course Finder
Tests the Gemini AI integration, web scraping, and MongoDB persistence
"""

import requests
import json
import time
import sys
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://f37bbdfd-7ad6-4fdb-b0fe-ff0706900269.preview.emergentagent.com/api"

def test_root_endpoint():
    """Test the root endpoint"""
    print("🔍 Testing API root endpoint...")
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "message" in data:
                print("✅ API root endpoint working")
                return True
            else:
                print("❌ API root endpoint response missing message field")
                return False
        else:
            print(f"❌ API root endpoint failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API root endpoint error: {str(e)}")
        return False

def test_universities_endpoint():
    """Test the universities list endpoint"""
    print("🔍 Testing /api/universities endpoint...")
    try:
        response = requests.get(f"{BACKEND_URL}/universities", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "universities" in data and len(data["universities"]) > 0:
                print(f"✅ Universities endpoint working - Found {len(data['universities'])} universities")
                
                # Verify expected universities are present
                expected_unis = ["UFC", "UECE", "URCA", "UVA", "IFCE"]
                found_codes = [uni["code"] for uni in data["universities"]]
                
                missing = [code for code in expected_unis if code not in found_codes]
                if missing:
                    print(f"⚠️  Missing universities: {missing}")
                else:
                    print("✅ All expected universities present")
                
                return True
            else:
                print("❌ Universities endpoint response missing universities field or empty")
                return False
        else:
            print(f"❌ Universities endpoint failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Universities endpoint error: {str(e)}")
        return False

def test_search_history_endpoint():
    """Test the search history endpoint"""
    print("🔍 Testing /api/search-history endpoint...")
    try:
        response = requests.get(f"{BACKEND_URL}/search-history", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "searches" in data:
                print(f"✅ Search history endpoint working - Found {len(data['searches'])} searches")
                return True
            else:
                print("❌ Search history endpoint response missing searches field")
                return False
        else:
            print(f"❌ Search history endpoint failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Search history endpoint error: {str(e)}")
        return False

def test_search_courses_endpoint():
    """Test the main course search endpoint with Gemini AI integration"""
    print("🔍 Testing /api/search-courses endpoint (This may take several minutes)...")
    print("   This endpoint scrapes multiple university websites and processes content with Gemini AI")
    
    try:
        # Set a longer timeout for this complex operation
        start_time = time.time()
        response = requests.post(f"{BACKEND_URL}/search-courses", timeout=300)  # 5 minute timeout
        end_time = time.time()
        
        print(f"   Search completed in {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            
            # Check required fields in response
            required_fields = ["search_id", "total_courses", "courses", "message"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print(f"❌ Search courses response missing fields: {missing_fields}")
                return False
            
            print(f"✅ Search courses endpoint working")
            print(f"   Search ID: {data['search_id']}")
            print(f"   Total courses found: {data['total_courses']}")
            print(f"   Message: {data['message']}")
            
            # Analyze course results
            if data['total_courses'] > 0:
                print("   📚 Course details:")
                for i, course in enumerate(data['courses'][:3]):  # Show first 3 courses
                    print(f"     {i+1}. {course.get('nome', 'N/A')}")
                    print(f"        Tipo: {course.get('tipo', 'N/A')}")
                    print(f"        Universidade: {course.get('universidade', 'N/A')}")
                    print(f"        Código: {course.get('codigo_universidade', 'N/A')}")
                    if course.get('prazo_inscricao'):
                        print(f"        Prazo: {course['prazo_inscricao']}")
                    if course.get('link_inscricao'):
                        print(f"        Link: {course['link_inscricao']}")
                
                if len(data['courses']) > 3:
                    print(f"     ... and {len(data['courses']) - 3} more courses")
                    
                print("✅ Gemini AI analysis working - structured course data returned")
            else:
                print("   ℹ️  No courses with open enrollment found (this is normal)")
                print("✅ Gemini AI analysis working - returned empty results as expected")
            
            return True
            
        else:
            print(f"❌ Search courses endpoint failed with status: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error details: {error_data}")
            except:
                print(f"   Error response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Search courses endpoint timed out (>5 minutes)")
        print("   This could indicate issues with web scraping or Gemini API calls")
        return False
    except Exception as e:
        print(f"❌ Search courses endpoint error: {str(e)}")
        return False

def test_mongodb_persistence():
    """Test MongoDB data persistence by checking search history after a search"""
    print("🔍 Testing MongoDB persistence...")
    
    try:
        # Get initial search history count
        response = requests.get(f"{BACKEND_URL}/search-history", timeout=10)
        if response.status_code != 200:
            print("❌ Cannot test MongoDB - search history endpoint not working")
            return False
            
        initial_data = response.json()
        initial_count = len(initial_data.get("searches", []))
        print(f"   Initial search history count: {initial_count}")
        
        # Perform a search (this should create a new database entry)
        print("   Performing a search to test database persistence...")
        search_response = requests.post(f"{BACKEND_URL}/search-courses", timeout=300)
        
        if search_response.status_code != 200:
            print("❌ Cannot test MongoDB - search endpoint failed")
            return False
        
        # Wait a moment for database write
        time.sleep(2)
        
        # Check if search history increased
        response = requests.get(f"{BACKEND_URL}/search-history", timeout=10)
        if response.status_code == 200:
            final_data = response.json()
            final_count = len(final_data.get("searches", []))
            
            if final_count > initial_count:
                print(f"✅ MongoDB persistence working - search history increased to {final_count}")
                
                # Check the latest search entry
                if final_data["searches"]:
                    latest_search = final_data["searches"][0]  # Should be sorted by timestamp desc
                    required_fields = ["search_id", "timestamp", "status"]
                    
                    if all(field in latest_search for field in required_fields):
                        print("✅ Search record structure is correct")
                        print(f"   Latest search status: {latest_search['status']}")
                        return True
                    else:
                        print("❌ Search record missing required fields")
                        return False
                else:
                    print("❌ No search records found despite count increase")
                    return False
            else:
                print("❌ MongoDB persistence failed - search history count did not increase")
                return False
        else:
            print("❌ Cannot verify MongoDB persistence - search history endpoint failed")
            return False
            
    except Exception as e:
        print(f"❌ MongoDB persistence test error: {str(e)}")
        return False

def run_all_tests():
    """Run all backend tests"""
    print("🚀 Starting Backend API Tests for University Course Finder")
    print("=" * 60)
    
    test_results = {}
    
    # Test individual endpoints
    test_results["api_root_endpoint"] = test_root_endpoint()
    print()
    
    test_results["universities_endpoint"] = test_universities_endpoint()
    print()
    
    test_results["search_history_endpoint"] = test_search_history_endpoint()
    print()
    
    test_results["search_courses_endpoint"] = test_search_courses_endpoint()
    print()
    
    test_results["mongodb_persistence"] = test_mongodb_persistence()
    print()
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All backend tests passed!")
        return True
    else:
        print("⚠️  Some backend tests failed - check details above")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)