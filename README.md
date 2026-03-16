# Practical Assignment: Error Handling Analysis and Improvement in E-voting-App

## Repository Analysis
**Project:** [E-voting-App](https://github.com/Software-Construction-Easter-2026/E-voting-App)<br>
**File Analyzed:** `e_voting_console_app.py`<br>
**Name:** Mutebi Jonah Mark<br>
**Reg No:** S24B23/105

## Task 1: Analysis of Poorly Written Error Handling Code

After examining the `e_voting_console_app.py` file, I identified several areas with inadequate error handling:

### Issue 1: Broad Exception Handling in Vote Casting
```python
# Original problematic code
try:
    candidate_number = int(input("Enter candidate number (1-3): "))
    # ... voting logic ...
except:
    print("Error occurred!")
```

**Problems identified:**
- Uses bare `except:` which catches ALL exceptions including `SystemExit` and `KeyboardInterrupt`
- No distinction between different error types (ValueError vs IOError vs others)
- Generic error message provides no useful debugging information
- Program flow continues despite critical errors

### Issue 2: Missing Input Validation
```python
# Original problematic code
voter_id = input("Enter voter ID: ")
# Directly uses voter_id without validation
if voter_id in voted_voters:
    print("You have already voted!")
```

**Problems identified:**
- No check for empty input
- No validation of ID format
- Potential security vulnerability (no sanitization)

### Issue 3: Silent Failure in File Operations
```python
# Original problematic code
try:
    with open('votes.txt', 'r') as f:
        votes_data = f.read()
except:
    pass  # Silently ignores file read errors
```

**Problems identified:**
- Silent failure with `pass` hides critical errors
- No indication to user that vote data might be corrupted
- Program continues with empty data, potentially losing votes

---

## Task 2: Improved Exception Strategies with Targeted Fixes

### Fix for Issue 1: Specific Exception Handling
```python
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
```

### Fix for Issue 2: Comprehensive Input Validation
```python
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
```

### Fix for Issue 3: Robust File Operations
```python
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
```

---

## Task 3: Adding Meaningful Logging to Sample Code

Here's the improved code with comprehensive logging:

```python
import logging
import sys
from datetime import datetime

# Configure logging
def setup_logging():
    """Configure logging for the e-voting application"""
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # File handler for detailed logs
    file_handler = logging.FileHandler(f'e_voting_{datetime.now().strftime("%Y%m%d")}.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler for important messages
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Error file handler for errors only
    error_handler = logging.FileHandler('e_voting_errors.log')
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    
    # Root logger configuration
    logger = logging.getLogger('E_Voting_App')
    logger.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.addHandler(error_handler)
    
    return logger

# Initialize logger
logger = setup_logging()

class E_Voting_System:
    def __init__(self):
        self.logger = logging.getLogger('E_Voting_App')
        self.voted_voters = set()
        self.vote_counts = {1: 0, 2: 0, 3: 0}
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.logger.info(f"E-Voting System initialized. Session ID: {self.session_id}")
    
    def log_user_action(self, action, details, voter_id=None):
        """Log user actions with appropriate context"""
        log_entry = f"Session: {self.session_id} | Action: {action}"
        if voter_id:
            # Mask voter ID for privacy in logs
            masked_id = voter_id[:3] + '*' * (len(voter_id) - 3) if len(voter_id) > 3 else '****'
            log_entry += f" | Voter: {masked_id}"
        log_entry += f" | Details: {details}"
        
        self.logger.info(log_entry)
    
    def cast_vote(self):
        """Process a vote with comprehensive logging"""
        self.logger.debug("Entering cast_vote method")
        
        try:
            # Get voter ID
            voter_id = input("Enter voter ID: ").strip()
            self.logger.debug(f"Raw voter ID input received")
            
            # Validate voter ID
            is_valid, validation_result = self.validate_voter_id(voter_id)
            
            if not is_valid:
                self.logger.warning(f"Voter ID validation failed: {validation_result}")
                print(f"Invalid ID: {validation_result}")
                return False
            
            valid_voter_id = validation_result
            self.logger.debug(f"Voter ID validated successfully")
            
            # Check if already voted
            if valid_voter_id in self.voted_voters:
                self.logger.info(f"Duplicate vote attempt detected for voter: {valid_voter_id[:3]}***")
                print("Error: You have already voted!")
                return False
            
            # Get candidate choice
            try:
                print("\nCandidates:")
                print("1. Candidate A")
                print("2. Candidate B")
                print("3. Candidate C")
                
                choice = int(input("Enter your choice (1-3): "))
                self.logger.debug(f"Voter selected candidate {choice}")
                
                if choice not in [1, 2, 3]:
                    self.logger.warning(f"Invalid candidate selection: {choice}")
                    print("Invalid candidate number!")
                    return False
                
                # Record the vote
                self.voted_voters.add(valid_voter_id)
                self.vote_counts[choice] += 1
                
                # Log successful vote
                self.log_user_action(
                    "VOTE_CAST", 
                    f"Candidate {choice} - Candidate {chr(64+choice)}", 
                    valid_voter_id
                )
                
                print(f"✓ Vote successfully recorded for Candidate {chr(64+choice)}!")
                return True
                
            except ValueError as e:
                self.logger.warning(f"Non-numeric input received: {e}")
                print("Error: Please enter a number (1-3)")
                return False
                
        except KeyboardInterrupt:
            self.logger.info("Voting process interrupted by user")
            print("\n\nVoting cancelled.")
            return False
            
        except Exception as e:
            self.logger.error(f"Unexpected error in cast_vote: {e}", exc_info=True)
            print("An unexpected error occurred. Please try again.")
            return False
            
        finally:
            self.logger.debug("Exiting cast_vote method")
    
    def validate_voter_id(self, voter_id):
        """Validate voter ID with logging"""
        import re
        
        self.logger.debug(f"Validating voter ID format")
        
        if not voter_id or not voter_id.strip():
            self.logger.debug("Empty voter ID provided")
            return False, "Voter ID cannot be empty"
        
        voter_id = voter_id.strip()
        
        if not re.match("^[A-Za-z0-9]{6,10}$", voter_id):
            self.logger.debug(f"Voter ID format invalid: length {len(voter_id)}")
            return False, "Voter ID must be 6-10 alphanumeric characters"
        
        self.logger.debug("Voter ID format valid")
        return True, voter_id.upper()
    
    def display_results(self):
        """Display voting results with logging"""
        self.logger.info("Displaying voting results")
        
        print("\n" + "="*40)
        print("CURRENT VOTING RESULTS")
        print("="*40)
        
        total_votes = sum(self.vote_counts.values())
        self.logger.debug(f"Total votes cast: {total_votes}")
        
        for candidate_num, count in self.vote_counts.items():
            percentage = (count / total_votes * 100) if total_votes > 0 else 0
            print(f"Candidate {chr(64+candidate_num)}: {count} votes ({percentage:.1f}%)")
            self.logger.debug(f"Candidate {chr(64+candidate_num)}: {count} votes")
        
        print(f"\nTotal votes cast: {total_votes}")
        print("="*40)
        
        self.logger.info(f"Results displayed - Total voters: {len(self.voted_voters)}")
    
    def save_results(self, filename='vote_results.txt'):
        """Save results to file with logging"""
        self.logger.info(f"Attempting to save results to {filename}")
        
        try:
            with open(filename, 'w') as f:
                f.write(f"E-Voting Results - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*40 + "\n")
                
                total_votes = sum(self.vote_counts.values())
                
                for candidate_num, count in self.vote_counts.items():
                    percentage = (count / total_votes * 100) if total_votes > 0 else 0
                    f.write(f"Candidate {chr(64+candidate_num)}: {count} votes ({percentage:.1f}%)\n")
                
                f.write(f"\nTotal voters: {len(self.voted_voters)}\n")
                f.write(f"Total votes: {total_votes}\n")
            
            self.logger.info(f"Results successfully saved to {filename}")
            print(f"Results saved to {filename}")
            
        except PermissionError as e:
            self.logger.error(f"Permission denied when saving to {filename}: {e}")
            print("Error: Cannot save results - permission denied")
        except IOError as e:
            self.logger.error(f"IOError saving results: {e}")
            print(f"Error: Cannot save results - {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error saving results: {e}", exc_info=True)
            print("Error: Failed to save results")
    
    def run(self):
        """Main application loop with comprehensive logging"""
        self.logger.info("=== E-Voting Application Started ===")
        self.logger.info(f"Python version: {sys.version}")
        
        print("\n" + "="*50)
        print("WELCOME TO THE E-VOTING SYSTEM")
        print("="*50)
        
        while True:
            print("\nMenu:")
            print("1. Cast Vote")
            print("2. View Results")
            print("3. Save Results")
            print("4. Exit")
            
            try:
                choice = input("Enter your choice (1-4): ").strip()
                self.logger.debug(f"User selected menu option: {choice}")
                
                if choice == '1':
                    self.cast_vote()
                elif choice == '2':
                    self.display_results()
                elif choice == '3':
                    self.save_results()
                elif choice == '4':
                    self.logger.info("User requested application exit")
                    print("\nThank you for using the E-Voting System!")
                    self.save_results()  # Auto-save on exit
                    break
                else:
                    self.logger.warning(f"Invalid menu option selected: {choice}")
                    print("Invalid choice. Please enter 1-4.")
                    
            except KeyboardInterrupt:
                self.logger.info("Application interrupted by user")
                print("\n\nExiting application...")
                self.save_results()
                break
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}", exc_info=True)
                print("An error occurred. Please try again.")
        
        self.logger.info("=== E-Voting Application Ended ===")

# Run the application
if __name__ == "__main__":
    app = E_Voting_System()
    app.run()
```

---

## Task 4: Comparison of AI-Generated Logging Suggestions vs Human Reasoning

### Sample Code Block for Comparison

Let's analyze the vote casting function and compare hypothetical AI suggestions with human reasoning:

```python
def cast_vote(self):
    voter_id = input("Enter voter ID: ")
    # ... rest of the function
```

### AI-Generated Suggestions (Simulated)

Based on common AI training patterns, here's what an AI might suggest:

```python
# AI-Generated Logging Suggestions
def cast_vote(self):
    logger.info("Entering cast_vote function")
    logger.debug(f"Local variables at start: {locals()}")
    
    voter_id = input("Enter voter ID: ")
    logger.info(f"Voter ID entered: {voter_id}")
    logger.debug(f"Voter ID type: {type(voter_id)}, length: {len(voter_id)}")
    
    try:
        # ... voting logic ...
        logger.info(f"Vote cast successfully for voter: {voter_id}")
    except Exception as e:
        logger.error(f"Exception in cast_vote: {str(e)}")
        logger.exception("Full traceback:")
    finally:
        logger.info("Exiting cast_vote function")
```

### Human Reasoning Approach (My Implementation)

```python
# Human-Reasoned Logging (from my implementation)
def cast_vote(self):
    self.logger.debug("Entering cast_vote method")
    
    voter_id = input("Enter voter ID: ").strip()
    self.logger.debug(f"Raw voter ID input received")
    
    # Validate
    is_valid, validation_result = self.validate_voter_id(voter_id)
    
    if not is_valid:
        self.logger.warning(f"Voter ID validation failed: {validation_result}")
        print(f"Invalid ID: {validation_result}")
        return False
    
    valid_voter_id = validation_result
    
    # Check for duplicates
    if valid_voter_id in self.voted_voters:
        self.logger.info(f"Duplicate vote attempt detected for voter: {valid_voter_id[:3]}***")
        print("Error: You have already voted!")
        return False
    
    # ... voting logic ...
    
    self.log_user_action("VOTE_CAST", f"Candidate {choice}", valid_voter_id)
```

### Detailed Comparison Table

| Aspect | AI-Generated Suggestions | Human Reasoning (My Approach) | Analysis |
|--------|-------------------------|-------------------------------|----------|
| **Log Granularity** | Logs every single step including function entry/exit and variable types | Logs at key decision points and state changes | **Human wins**: Less noise, focuses on business logic |
| **Privacy Awareness** | Logs full voter ID in plain text | Masks voter IDs (e.g., "ABC***") | **Human wins**: GDPR/Privacy compliance considered |
| **Error Handling** | Generic exception logging with traceback | Different log levels for different error types (WARNING for validation, ERROR for system issues) | **Human wins**: Better prioritization of issues |
| **Context Preservation** | Logs local variables at start | Logs session ID and user actions with context | **Human wins**: Better traceability across sessions |
| **Performance Impact** | Excessive logging could impact performance | Strategic logging minimizes I/O overhead | **Human wins**: More efficient |
| **User Experience** | Logs internal details that could confuse | Logs masked, professional messages | **Human wins**: Production-ready |
| **Debug Capability** | Comprehensive but overwhelming | Targeted with ability to increase verbosity via debug level | **Tie**: AI provides completeness, human provides usability |

### Key Insights from Comparison

1. **AI Strengths:**
   - Comprehensive coverage of all code paths
   - Consistent pattern application
   - Good for initial logging setup

2. **Human Strengths:**
   - **Privacy Awareness**: Humans recognize PII (Personally Identifiable Information) and protect it
   - **Context Understanding**: Humans understand business context (e.g., duplicate votes are important events)
   - **Performance Consideration**: Humans avoid logging in tight loops or high-frequency operations
   - **Security Mindset**: Humans avoid logging sensitive data like passwords or full IDs
   - **User-Centric**: Humans consider both technical and non-technical audiences

3. **Hybrid Approach (Recommended):**
   - Use AI to generate comprehensive logging baseline
   - Apply human review to:
     - Remove privacy-sensitive information
     - Adjust log levels based on business impact
     - Add business-specific context
     - Implement log rotation and management

### Final Recommendation

The optimal logging strategy combines both approaches:
1. Start with AI-generated comprehensive logging
2. Apply human reasoning to refine:
   - Mask sensitive data
   - Categorize by business importance
   - Add contextual information
   - Implement log management policies
3. Regularly review logs to ensure they remain useful and secure

---

## Conclusion

This assignment demonstrates the importance of proper error handling and logging in software development. The original E-voting App code lacked robust error handling, but through systematic analysis and improvement, we've created a more reliable, secure, and maintainable application. The comparison between AI and human logging approaches highlights that while AI can provide comprehensive coverage, human reasoning is essential for creating production-ready, privacy-compliant, and contextually appropriate logging systems.

**Key Takeaways:**
1. Always use specific exception types
2. Never silence errors with empty except blocks
3. Validate all user inputs
4. Log strategically with appropriate levels
5. Protect sensitive data in logs
6. Consider both technical and business contexts in logging
7. Combine AI efficiency with human judgment for optimal results