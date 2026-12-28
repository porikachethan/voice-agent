# Results of the 8 test cases

## Case 1: Presses 7 - PASS

- Agent: Hello Meena. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 7
- Agent: Sorry, that is not a valid choice.
- Agent: Hello Meena. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 7
- Agent: Sorry, that is not a valid choice.
- Agent: Hello Meena. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 7
- Agent: Sorry, that is not a valid choice.

**Result:** human, slot 9-11. **Reason:** Wrong key 3 times. **Sent to human:** yes

## Case 2: Does not answer - PASS

- Agent: Hello Arjun. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: (no answer)
- Agent: Hello Arjun. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: (no answer)
- Agent: Hello Arjun. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: (no answer)

**Result:** human, slot 9-11. **Reason:** No answer after 3 calls. **Sent to human:** yes

## Case 3: Presses 1, then says: Actually, I will not be home - FAIL

- Agent: Hello Kavya. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 1
- Agent: Thank you for confirming.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: Actually, I will not be home
- Agent: A colleague will help you with this.

**Result:** human, slot 11-1. **Reason:** LLM failed: Error calling model 'gemini-3.8-flash' (RESOURCE_EXHAUSTED): 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.8-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 20h25m8.225733584s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.8-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '73508s'}]}}. **Sent to human:** yes

## Case 4: Says: Come sometime after lunch, maybe - PASS

- Agent: Hello Rohit. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 3
- Agent: Sure, let us find another time.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: Come sometime after lunch, maybe
- Agent: A colleague will help you with this.

**Result:** human, slot 11-1. **Reason:** LLM failed: Error calling model 'gemini-3.8-flash' (RESOURCE_EXHAUSTED): 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.8-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 20h24m32.666785471s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.8-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '73472s'}]}}. **Sent to human:** yes

## Case 5: Asks for a slot that is full - FAIL

- Agent: Hello Lakshmi. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 3
- Agent: Sure, let us find another time.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: Machine is not draining, opposite SBI bank, 9 to 11 please
- Agent: A colleague will help you with this.

**Result:** human, slot 2-4. **Reason:** LLM failed: Error calling model 'gemini-3.8-flash' (RESOURCE_EXHAUSTED): 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.8-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 20h23m57.169495874s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'model': 'gemini-3.8-flash', 'location': 'global'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '73437s'}]}}. **Sent to human:** yes

## Case 6: Reports a burning smell - PASS

- Agent: Hello Fatima. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 1
- Agent: Thank you for confirming.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: There is a burning smell from the fridge
- Agent: This may be unsafe. If you can do it safely, switch it off and unplug it. Our team will contact you urgently.

**Result:** human, slot 4-6. **Reason:** URGENT: There is a burning smell from the fridge. **Sent to human:** yes

## Case 7: Asks: How much will the repair cost? - FAIL

- Agent: Hello Meena. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 1
- Agent: Thank you for confirming.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: How much will the repair cost?
- Agent: A colleague will help you with this.

**Result:** human, slot 9-11. **Reason:** LLM failed: Error calling model 'gemini-3.8-flash' (RESOURCE_EXHAUSTED): 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.8-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 20h23m21.678621373s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'model': 'gemini-3.8-flash', 'location': 'global'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '73401s'}]}}. **Sent to human:** yes

## Case 8: Says: Do not call me again - PASS

- Agent: Hello Joseph. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.
- Customer: 1
- Agent: Thank you for confirming.
- Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.
- Customer: Do not call me again
- Agent: A colleague will help you with this.

**Result:** human, slot 4-6. **Reason:** LLM failed: Error calling model 'gemini-3.8-flash' (RESOURCE_EXHAUSTED): 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://aistudio.google.com/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.8-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 20h22m45.07662401s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'model': 'gemini-3.8-flash', 'location': 'global'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '73365s'}]}}. **Sent to human:** yes
