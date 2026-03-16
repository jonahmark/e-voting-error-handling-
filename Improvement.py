#Specific Exception Handling
# Improved code with targeted exception handling
def cast_vote():
    max_attempts = 3
    attempts = 0
    
    while attempts < max_attempts:
        try:
            candidate_input = input("Enter candidate number (1-3): ")
            candidate_number = int(candidate_input)
            
            if candidate_number not in [1, 2, 3]:
                print("Please enter a number between 1 and 3.")
                attempts += 1
                continue
                
            # Process the vote
            print(f"Vote cast for candidate {candidate_number}")
            return True
            
        except ValueError:
            attempts += 1
            remaining = max_attempts - attempts
            print(f"Invalid input! Please enter a number. {remaining} attempts remaining.")
        except KeyboardInterrupt:
            print("\nVoting cancelled by user.")
            return False
        except Exception as e:
            print(f"Unexpected error: {e}")
            # Log the error for debugging
            return False
    
    print("Too many invalid attempts. Voting cancelled.")
    return False




#Comprehensive Input Validation
# Improved code with validation
import re

def validate_voter_id(voter_id):
    """
    Validates voter ID format:
    - Must not be empty
    - Must be alphanumeric
    - Must be 6-10 characters long
    """
    if not voter_id or not voter_id.strip():
        return False, "Voter ID cannot be empty"
    
    voter_id = voter_id.strip()
    
    if not re.match("^[A-Za-z0-9]{6,10}$", voter_id):
        return False, "Voter ID must be 6-10 alphanumeric characters"
    
    return True, voter_id.upper()

# Usage in main program
voted_voters = set()
voter_id = input("Enter voter ID: ")
is_valid, result = validate_voter_id(voter_id)

if not is_valid:
    print(f"Validation Error: {result}")
    # Handle invalid input appropriately
else:
    valid_voter_id = result
    if valid_voter_id in voted_voters:
        print("You have already voted!")
    else:
        # Proceed with voting
        pass


#Robust File Operations
# Improved code with proper file handling
import os
import logging

def load_vote_data(filename='votes.txt'):
    """
    Safely loads vote data with comprehensive error handling
    """
    votes_data = {}
    
    try:
        if not os.path.exists(filename):
            print(f"Notice: {filename} not found. Starting with empty vote data.")
            return votes_data
            
        with open(filename, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):  # Skip comments and empty lines
                    continue
                    
                try:
                    # Assuming format: "candidate_id:vote_count"
                    candidate, count = line.split(':')
                    votes_data[candidate.strip()] = int(count.strip())
                except ValueError as e:
                    print(f"Warning: Skipping malformed line {line_num}: {line}")
                    # Log the error for debugging
                    with open('error_log.txt', 'a') as log:
                        log.write(f"Malformed data at line {line_num}: {line}\n")
                except Exception as e:
                    print(f"Unexpected error processing line {line_num}: {e}")
                    
    except PermissionError:
        print(f"Error: No permission to read {filename}")
        return None
    except IOError as e:
        print(f"Error reading file {filename}: {e}")
        return None
        
    return votes_data

def save_vote_data(votes_data, filename='votes.txt'):
    """
    Safely saves vote data with backup
    """
    backup_filename = filename + '.backup'
    
    try:
        # Create backup if original exists
        if os.path.exists(filename):
            import shutil
            shutil.copy2(filename, backup_filename)
            
        # Save new data
        with open(filename, 'w') as f:
            for candidate, count in votes_data.items():
                f.write(f"{candidate}:{count}\n")
                
        print(f"Vote data successfully saved to {filename}")
        return True
        
    except PermissionError:
        print(f"Error: No permission to write to {filename}")
        return False
    except IOError as e:
        print(f"Error saving vote data: {e}")
        # Attempt to restore from backup
        if os.path.exists(backup_filename):
            import shutil
            shutil.copy2(backup_filename, filename)
            print("Restored from backup.")
        return False