#!/usr/bin/env python3
"""
Patient API Testing Script
Tests all patient endpoints automatically
"""

import requests
import json
from datetime import datetime
import time

# Configuration
BASE_URL = "http://localhost:8000/api/patients"
TEST_USER = {
    "first_name": "TestUser",
    "last_name": "Automation",
    "email": f"test.auto.{int(time.time())}@example.com",
    "password": "TestPassword123!",
    "confirm_password": "TestPassword123!",
    "phone": "+1234567890",
    "date_of_birth": "1990-05-15",
    "gender": "Male",
    "address": "Test Address, Test City"
}

class PatientAPITester:
    def __init__(self, base_url):
        self.base_url = base_url
        self.patient_id = None
        self.session = requests.Session()
        self.results = []
    
    def log(self, endpoint, method, status, success, response=None):
        """Log test result"""
        result = {
            "endpoint": endpoint,
            "method": method,
            "status": status,
            "success": success,
            "timestamp": datetime.now().isoformat()
        }
        if response:
            result["response"] = response
        self.results.append(result)
        
        status_icon = "✅" if success else "❌"
        print(f"{status_icon} {method:6} {endpoint:45} → {status}")
    
    def test_register(self):
        """Test patient registration"""
        print("\n" + "="*70)
        print("1. TESTING REGISTRATION")
        print("="*70)
        
        endpoint = "/register"
        try:
            response = self.session.post(
                f"{self.base_url}{endpoint}",
                json=TEST_USER,
                timeout=5
            )
            
            if response.status_code == 201:
                data = response.json()
                self.patient_id = data.get("patient_id")
                self.log(endpoint, "POST", response.status_code, True, data)
                print(f"  → Patient ID: {self.patient_id}")
                return True
            else:
                self.log(endpoint, "POST", response.status_code, False, response.text)
                return False
        except Exception as e:
            self.log(endpoint, "POST", 500, False, str(e))
            return False
    
    def test_login(self):
        """Test patient login"""
        print("\n" + "="*70)
        print("2. TESTING LOGIN")
        print("="*70)
        
        endpoint = "/login"
        try:
            response = self.session.post(
                f"{self.base_url}{endpoint}",
                json={
                    "email": TEST_USER["email"],
                    "password": TEST_USER["password"]
                },
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "POST", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "POST", 500, False, str(e))
            return False
    
    def test_get_details(self):
        """Test get patient details"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("3. TESTING GET PATIENT DETAILS")
        print("="*70)
        
        endpoint = f"/{self.patient_id}"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_get_profile(self):
        """Test get complete patient profile"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("4. TESTING GET COMPLETE PROFILE (⭐ RECOMMENDED)")
        print("="*70)
        
        endpoint = f"/profile/{self.patient_id}"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_update_profile(self):
        """Test update patient profile"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("5. TESTING UPDATE PROFILE")
        print("="*70)
        
        endpoint = f"/update/{self.patient_id}"
        update_data = {
            "phone": "+9876543210",
            "address": "Updated Address, Updated City"
        }
        
        try:
            response = self.session.put(
                f"{self.base_url}{endpoint}",
                json=update_data,
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "PUT", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "PUT", 500, False, str(e))
            return False
    
    def test_dashboard(self):
        """Test get dashboard"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("6. TESTING DASHBOARD")
        print("="*70)
        
        endpoint = f"/dashboard/{self.patient_id}"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_sessions(self):
        """Test get sessions"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("7. TESTING SESSIONS")
        print("="*70)
        
        endpoint = f"/sessions/{self.patient_id}"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_stats(self):
        """Test get statistics"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("8. TESTING STATISTICS")
        print("="*70)
        
        endpoint = f"/stats/{self.patient_id}"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_search(self):
        """Test search patients"""
        print("\n" + "="*70)
        print("9. TESTING SEARCH")
        print("="*70)
        
        endpoint = f"/search?query=TestUser&limit=10"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_list_patients(self):
        """Test list all patients"""
        print("\n" + "="*70)
        print("10. TESTING LIST ALL PATIENTS")
        print("="*70)
        
        endpoint = "/?skip=0&limit=10"
        try:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "GET", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "GET", 500, False, str(e))
            return False
    
    def test_change_password(self):
        """Test change password"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("11. TESTING CHANGE PASSWORD")
        print("="*70)
        
        endpoint = f"/change-password/{self.patient_id}"
        change_data = {
            "old_password": TEST_USER["password"],
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!"
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}{endpoint}",
                json=change_data,
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "POST", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "POST", 500, False, str(e))
            return False
    
    def test_delete(self):
        """Test soft delete patient"""
        if not self.patient_id:
            print("⚠️  Skipping: No patient_id available")
            return False
        
        print("\n" + "="*70)
        print("12. TESTING DELETE (SOFT DELETE)")
        print("="*70)
        
        endpoint = f"/softDelete/{self.patient_id}"
        try:
            response = self.session.delete(
                f"{self.base_url}{endpoint}",
                timeout=5
            )
            
            success = response.status_code == 200
            self.log(endpoint, "DELETE", response.status_code, success, response.json() if success else response.text)
            return success
        except Exception as e:
            self.log(endpoint, "DELETE", 500, False, str(e))
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "🔬 " + "="*66 + " 🔬")
        print("       PATIENT API COMPREHENSIVE TESTING SUITE")
        print("🔬 " + "="*66 + " 🔬\n")
        print(f"Base URL: {self.base_url}")
        print(f"Test User Email: {TEST_USER['email']}")
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        try:
            # Authentication tests
            self.test_register()
            self.test_login()
            
            # Profile tests
            self.test_get_details()
            self.test_get_profile()
            self.test_update_profile()
            
            # Dashboard and analytics
            self.test_dashboard()
            self.test_sessions()
            self.test_stats()
            
            # Search and list
            self.test_search()
            self.test_list_patients()
            
            # Account management
            self.test_change_password()
            self.test_delete()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Testing interrupted by user")
        except Exception as e:
            print(f"\n\n❌ Unexpected error: {e}")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)
        
        passed = sum(1 for r in self.results if r["success"])
        failed = sum(1 for r in self.results if not r["success"])
        total = len(self.results)
        
        print(f"\n✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {failed}/{total}")
        print(f"📈 Success Rate: {(passed/total*100):.1f}%\n")
        
        if failed > 0:
            print("Failed Tests:")
            for result in self.results:
                if not result["success"]:
                    print(f"  • {result['method']} {result['endpoint']} → {result['status']}")
        
        print("\nDetailed Results Saved to: test_results.json")
        
        # Save results to file
        with open("test_results.json", "w") as f:
            json.dump(self.results, f, indent=2)
        
        print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70 + "\n")

if __name__ == "__main__":
    tester = PatientAPITester(BASE_URL)
    tester.run_all_tests()
