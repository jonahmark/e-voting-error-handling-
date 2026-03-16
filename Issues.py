#Broad Exception Handling in Vote Casting
# Original problematic code
try:
    candidate_number = int(input("Enter candidate number (1-3): "))
    # ... voting logic ...
except:
    print("Error occurred!")



#Missing Input Validation
# Original problematic code
voted_voters = set() 
voter_id = input("Enter voter ID: ")
# Directly uses voter_id without validation
if voter_id in voted_voters:
    print("You have already voted!")



# Silent Failure in File Operations
# Original problematic code
try:
    with open('votes.txt', 'r') as f:
        votes_data = f.read()
except:
    pass  # Silently ignores file read errors
