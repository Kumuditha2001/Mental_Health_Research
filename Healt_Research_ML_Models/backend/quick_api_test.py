import requests
import json
import time

BASE_URL = 'http://localhost:8000/api/patients'
print('=' * 60)
print('PATIENT API COMPREHENSIVE TESTING')
print('=' * 60)

# Test 1: Register
print('\n[1] Testing REGISTRATION...')
email = f'test{int(time.time())}@example.com'
resp = requests.post(f'{BASE_URL}/register', json={
    'first_name': 'TestFirst',
    'last_name': 'TestLast',
    'email': email,
    'password': 'TestPass123',
    'confirm_password': 'TestPass123'
})
print(f'Status: {resp.status_code}')
success_count = 0

if resp.status_code == 201:
    data = resp.json()
    patient_id = data['patient_id']
    print(f'SUCCESS: Registered user {email}')
    print(f'Patient ID: {patient_id}')
    success_count += 1
    
    # Test 2: Login
    print('\n[2] Testing LOGIN...')
    resp2 = requests.post(f'{BASE_URL}/login', json={
        'email': email,
        'password': 'TestPass123'
    })
    print(f'Status: {resp2.status_code}')
    if resp2.status_code == 200:
        print('SUCCESS: Login worked')
        success_count += 1
        
        # Test 3: Get Profile
        print('\n[3] Testing GET PROFILE...')
        resp3 = requests.get(f'{BASE_URL}/profile/{patient_id}')
        print(f'Status: {resp3.status_code}')
        if resp3.status_code == 200:
            print('SUCCESS: Got profile')
            success_count += 1
        
        # Test 4: Update Profile
        print('\n[4] Testing UPDATE PROFILE...')
        resp4 = requests.put(f'{BASE_URL}/update/{patient_id}', json={'phone': '+12345678'})
        print(f'Status: {resp4.status_code}')
        if resp4.status_code == 200:
            print('SUCCESS: Updated profile')
            success_count += 1
        
        # Test 5: Get Dashboard
        print('\n[5] Testing GET DASHBOARD...')
        resp5 = requests.get(f'{BASE_URL}/dashboard/{patient_id}')
        print(f'Status: {resp5.status_code}')
        if resp5.status_code == 200:
            print('SUCCESS: Got dashboard')
            success_count += 1
        
        # Test 6: Get Sessions
        print('\n[6] Testing GET SESSIONS...')
        resp6 = requests.get(f'{BASE_URL}/sessions/{patient_id}')
        print(f'Status: {resp6.status_code}')
        if resp6.status_code == 200:
            print('SUCCESS: Got sessions')
            success_count += 1
        
        # Test 7: Get Stats
        print('\n[7] Testing GET STATS...')
        resp7 = requests.get(f'{BASE_URL}/stats/{patient_id}')
        print(f'Status: {resp7.status_code}')
        if resp7.status_code == 200:
            print('SUCCESS: Got statistics')
            success_count += 1
        
        # Test 8: List Patients
        print('\n[8] Testing LIST PATIENTS...')
        resp8 = requests.get(f'{BASE_URL}?skip=0&limit=10')
        print(f'Status: {resp8.status_code}')
        if resp8.status_code == 200:
            print('SUCCESS: Listed patients')
            success_count += 1
        
        # Test 9: Search Patients
        print('\n[9] Testing SEARCH PATIENTS...')
        resp9 = requests.get(f'{BASE_URL}/search?query=Test&limit=10')
        print(f'Status: {resp9.status_code}')
        if resp9.status_code == 200:
            print('SUCCESS: Searched patients')
            success_count += 1
        
        # Test 10: Get Count
        print('\n[10] Testing GET COUNT...')
        resp10 = requests.get(f'{BASE_URL}/stats/count')
        print(f'Status: {resp10.status_code}')
        if resp10.status_code == 200:
            total = resp10.json().get('total_patients')
            print(f'SUCCESS: Got count - Total patients: {total}')
            success_count += 1
        
        print('\n' + '=' * 60)
        print(f'TESTS PASSED: {success_count}/10')
        print('=' * 60)
    else:
        print(f'ERROR in login: {resp2.text}')
else:
    print(f'ERROR in registration: {resp.text}')
