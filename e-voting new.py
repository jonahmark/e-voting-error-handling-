"""
E-Voting Console Application
Improved Version with Comprehensive Error Handling and Logging
Author: Enhanced for Software Construction Assignment
Date: March 2026
"""

import logging
import sys
import os
import re
import shutil
from datetime import datetime
from typing import Dict, Set, Tuple, Optional

# ============================================
# LOGGING CONFIGURATION
# ============================================

def setup_logging() -> logging.Logger:
    """
    Configure comprehensive logging for the e-voting application.
    Sets up multiple handlers with different log levels and formats.
    """
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Generate log filename with current date
    current_date = datetime.now().strftime("%Y%m%d")
    detailed_log = os.path.join(log_dir, f'e_voting_detailed_{current_date}.log')
    error_log = os.path.join(log_dir, f'e_voting_errors_{current_date}.log')
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # File handler for detailed logs (DEBUG and above)
    file_handler = logging.FileHandler(detailed_log, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler for important messages (INFO and above)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Error file handler for errors only (ERROR and above)
    error_handler = logging.FileHandler(error_log, encoding='utf-8')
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

# ============================================
# CUSTOM EXCEPTIONS
# ============================================

class VotingError(Exception):
    """Base exception for voting system errors"""
    pass

class InvalidVoterIDError(VotingError):
    """Raised when voter ID validation fails"""
    pass

class DuplicateVoteError(VotingError):
    """Raised when a voter attempts to vote twice"""
    pass

class FileOperationError(VotingError):
    """Raised when file operations fail"""
    pass

class CandidateNotFoundError(VotingError):
    """Raised when an invalid candidate is selected"""
    pass

# ============================================
# MAIN VOTING SYSTEM CLASS
# ============================================

class E_Voting_System:
    """
    Enhanced E-Voting System with robust error handling and logging.
    """
    
    # Class constants
    VALID_CANDIDATES = {1: "Candidate A", 2: "Candidate B", 3: "Candidate C"}
    MAX_VALIDATION_ATTEMPTS = 3
    VOTER_ID_PATTERN = r"^[A-Za-z0-9]{6,10}$"
    
    def __init__(self):
        """Initialize the voting system with empty data structures."""
        self.logger = logging.getLogger('E_Voting_App')
        self.voted_voters: Set[str] = set()
        self.vote_counts: Dict[int, int] = {1: 0, 2: 0, 3: 0}
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.validation_attempts = 0
        
        self.logger.info(f"=== E-Voting System initialized ===")
        self.logger.info(f"Session ID: {self.session_id}")
        self.logger.info(f"Python version: {sys.version}")
        self.logger.debug(f"Initial vote counts: {self.vote_counts}")
        
        # Attempt to load existing data
        self._load_existing_data()
    
    def _load_existing_data(self) -> None:
        """Attempt to load previously saved voting data."""
        data_file = 'voting_data.txt'
        backup_file = 'voting_data.backup'
        
        self.logger.debug(f"Attempting to load existing data from {data_file}")
        
        # Try primary file first, then backup
        for file_path in [data_file, backup_file]:
            if os.path.exists(file_path):
                try:
                    self._load_from_file(file_path)
                    self.logger.info(f"Successfully loaded data from {file_path}")
                    return
                except Exception as e:
                    self.logger.warning(f"Failed to load from {file_path}: {e}")
                    continue
        
        self.logger.info("No existing voting data found. Starting fresh.")
    
    def _load_from_file(self, filename: str) -> None:
        """
        Load voting data from a file with comprehensive error handling.
        
        Args:
            filename: Path to the data file
            
        Raises:
            FileOperationError: If file reading fails
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Skip comments and empty lines
                    if not line or line.startswith('#'):
                        continue
                    
                    try:
                        # Expected format: "voter_id:candidate_number"
                        if ':' in line:
                            voter_id, candidate = line.split(':', 1)
                            voter_id = voter_id.strip()
                            
                            # Validate and add voter
                            if self._validate_voter_id_format(voter_id):
                                self.voted_voters.add(voter_id.upper())
                                
                                # Update vote count if candidate number provided
                                if candidate.strip().isdigit():
                                    cand_num = int(candidate.strip())
                                    if cand_num in self.VALID_CANDIDATES:
                                        self.vote_counts[cand_num] += 1
                            else:
                                self.logger.warning(f"Invalid voter ID format in line {line_num}: {voter_id}")
                    
                    except ValueError as e:
                        self.logger.warning(f"Malformed data at line {line_num}: {line} - {e}")
                    except Exception as e:
                        self.logger.error(f"Unexpected error processing line {line_num}: {e}")
                        
        except FileNotFoundError:
            self.logger.debug(f"File {filename} not found")
            raise FileOperationError(f"File {filename} not found")
        except PermissionError:
            self.logger.error(f"Permission denied reading {filename}")
            raise FileOperationError(f"Permission denied reading {filename}")
        except Exception as e:
            self.logger.error(f"Error reading file {filename}: {e}", exc_info=True)
            raise FileOperationError(f"Failed to read {filename}: {e}")
    
    def _validate_voter_id_format(self, voter_id: str) -> bool:
        """
        Validate the format of a voter ID.
        
        Args:
            voter_id: The voter ID to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not voter_id or not isinstance(voter_id, str):
            return False
        
        voter_id = voter_id.strip()
        return bool(re.match(self.VOTER_ID_PATTERN, voter_id))
    
    def _mask_voter_id(self, voter_id: str) -> str:
        """
        Mask a voter ID for privacy in logs.
        
        Args:
            voter_id: The voter ID to mask
            
        Returns:
            Masked voter ID
        """
        if not voter_id:
            return "****"
        
        voter_id = voter_id.strip()
        if len(voter_id) <= 3:
            return "*" * len(voter_id)
        
        return voter_id[:3] + "*" * (len(voter_id) - 3)
    
    def log_user_action(self, action: str, details: str, voter_id: Optional[str] = None) -> None:
        """
        Log user actions with appropriate context and privacy protection.
        
        Args:
            action: The action being performed
            details: Additional details about the action
            voter_id: Optional voter ID (will be masked)
        """
        log_entry = f"Session: {self.session_id} | Action: {action}"
        
        if voter_id:
            masked_id = self._mask_voter_id(voter_id)
            log_entry += f" | Voter: {masked_id}"
        
        log_entry += f" | Details: {details}"
        self.logger.info(log_entry)
    
    def validate_voter_id(self, voter_id: str) -> Tuple[bool, str]:
        """
        Comprehensive voter ID validation with detailed feedback.
        
        Args:
            voter_id: The voter ID to validate
            
        Returns:
            Tuple of (is_valid, message/validated_id)
        """
        self.logger.debug(f"Validating voter ID")
        
        # Check for empty input
        if not voter_id or not voter_id.strip():
            self.logger.debug("Empty voter ID provided")
            return False, "Voter ID cannot be empty"
        
        voter_id = voter_id.strip()
        
        # Check length
        if len(voter_id) < 6:
            return False, f"Voter ID too short ({len(voter_id)} chars). Minimum 6 characters required."
        
        if len(voter_id) > 10:
            return False, f"Voter ID too long ({len(voter_id)} chars). Maximum 10 characters allowed."
        
        # Check alphanumeric
        if not re.match(self.VOTER_ID_PATTERN, voter_id):
            invalid_chars = re.sub(r'[A-Za-z0-9]', '', voter_id)
            if invalid_chars:
                return False, f"Voter ID contains invalid characters: {invalid_chars}"
            return False, "Voter ID must be alphanumeric (letters and numbers only)"
        
        self.logger.debug("Voter ID format valid")
        return True, voter_id.upper()
    
    def cast_vote(self) -> bool:
        """
        Process a vote with comprehensive validation, error handling, and logging.
        
        Returns:
            True if vote was successfully cast, False otherwise
        """
        self.logger.debug("Entering cast_vote method")
        self.validation_attempts = 0
        
        try:
            print("\n" + "="*50)
            print("CAST YOUR VOTE")
            print("="*50)
            
            # Step 1: Get and validate voter ID
            while self.validation_attempts < self.MAX_VALIDATION_ATTEMPTS:
                voter_id = input("\nEnter your Voter ID (6-10 alphanumeric characters): ").strip()
                self.logger.debug(f"Raw voter ID input received")
                
                is_valid, validation_result = self.validate_voter_id(voter_id)
                
                if not is_valid:
                    self.validation_attempts += 1
                    remaining = self.MAX_VALIDATION_ATTEMPTS - self.validation_attempts
                    self.logger.warning(f"Voter ID validation failed: {validation_result}")
                    print(f"❌ Invalid ID: {validation_result}")
                    
                    if remaining > 0:
                        print(f"   {remaining} attempt(s) remaining.")
                    continue
                
                valid_voter_id = validation_result
                self.logger.debug(f"Voter ID validated successfully")
                break
            else:
                # Max attempts reached
                self.logger.warning(f"Max validation attempts reached for voter")
                print("\n❌ Too many invalid attempts. Please restart the application.")
                return False
            
            # Step 2: Check for duplicate voting
            if valid_voter_id in self.voted_voters:
                self.logger.info(f"Duplicate vote attempt detected for voter: {self._mask_voter_id(valid_voter_id)}")
                print("\n❌ Error: You have already voted! Each voter can only vote once.")
                return False
            
            # Step 3: Display candidates and get choice
            print("\n" + "-"*30)
            print("CANDIDATES:")
            print("-"*30)
            for num, name in self.VALID_CANDIDATES.items():
                print(f"{num}. {name}")
            
            # Get candidate choice with validation
            candidate_choice = self._get_candidate_choice()
            if candidate_choice is None:
                return False
            
            # Step 4: Record the vote
            self.voted_voters.add(valid_voter_id)
            self.vote_counts[candidate_choice] += 1
            
            # Step 5: Log and confirm success
            candidate_name = self.VALID_CANDIDATES[candidate_choice]
            self.log_user_action(
                "VOTE_CAST", 
                f"Voted for {candidate_name}", 
                valid_voter_id
            )
            
            print(f"\n✅ VOTE SUCCESSFULLY RECORDED!")
            print(f"   You voted for: {candidate_name}")
            
            # Auto-save after each vote
            self._auto_save()
            
            return True
            
        except KeyboardInterrupt:
            self.logger.info("Voting process interrupted by user")
            print("\n\n⚠️ Voting cancelled.")
            return False
            
        except Exception as e:
            self.logger.error(f"Unexpected error in cast_vote: {e}", exc_info=True)
            print("\n❌ An unexpected error occurred. Please try again or contact support.")
            return False
            
        finally:
            self.logger.debug("Exiting cast_vote method")
    
    def _get_candidate_choice(self) -> Optional[int]:
        """
        Get and validate candidate choice from user.
        
        Returns:
            Candidate number if valid, None if cancelled or invalid
        """
        attempts = 0
        max_attempts = 3
        
        while attempts < max_attempts:
            try:
                choice_input = input("\nEnter your choice (1-3): ").strip()
                
                if not choice_input:
                    print("❌ Input cannot be empty.")
                    attempts += 1
                    continue
                
                choice = int(choice_input)
                
                if choice not in self.VALID_CANDIDATES:
                    print(f"❌ Invalid choice. Please enter 1, 2, or 3.")
                    attempts += 1
                    continue
                
                return choice
                
            except ValueError:
                attempts += 1
                remaining = max_attempts - attempts
                self.logger.warning(f"Non-numeric input received")
                print(f"❌ Please enter a number (1-3). {remaining} attempts remaining.")
        
        self.logger.warning("Max candidate selection attempts reached")
        print("\n❌ Too many invalid attempts. Vote cancelled.")
        return None
    
    def _auto_save(self) -> None:
        """Automatically save after each vote."""
        try:
            self._save_to_file('voting_data.txt')
            self.logger.debug("Auto-save completed successfully")
        except Exception as e:
            self.logger.error(f"Auto-save failed: {e}")
            print("\n⚠️ Warning: Vote recorded but auto-save failed. Please save manually.")
    
    def _save_to_file(self, filename: str) -> bool:
        """
        Save voting data to a file with backup.
        
        Args:
            filename: Name of the file to save to
            
        Returns:
            True if save successful, False otherwise
        """
        backup_file = filename + '.backup'
        temp_file = filename + '.tmp'
        
        try:
            # Create backup if original exists
            if os.path.exists(filename):
                shutil.copy2(filename, backup_file)
                self.logger.debug(f"Backup created: {backup_file}")
            
            # Write to temporary file first
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(f"# E-Voting Data - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Session: {self.session_id}\n")
                f.write("# Format: voter_id:candidate_number\n")
                f.write("#" + "="*50 + "\n\n")
                
                # Write all votes
                for voter_id in sorted(self.voted_voters):
                    # Find which candidate this voter chose (simplified - in real app, store this mapping)
                    # For this demo, we'll just mark as voted without candidate mapping
                    f.write(f"{voter_id}:voted\n")
            
            # Replace original with temporary file
            shutil.move(temp_file, filename)
            self.logger.info(f"Data successfully saved to {filename}")
            return True
            
        except PermissionError as e:
            self.logger.error(f"Permission denied when saving to {filename}: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error saving to {filename}: {e}", exc_info=True)
            
            # Try to restore from backup
            if os.path.exists(backup_file):
                try:
                    shutil.copy2(backup_file, filename)
                    self.logger.info(f"Restored from backup: {backup_file}")
                except Exception as restore_error:
                    self.logger.error(f"Failed to restore from backup: {restore_error}")
            
            return False
    
    def display_results(self) -> None:
        """Display current voting results with formatting."""
        self.logger.info("Displaying voting results")
        
        print("\n" + "="*50)
        print("CURRENT VOTING RESULTS")
        print("="*50)
        
        total_votes = sum(self.vote_counts.values())
        self.logger.debug(f"Total votes cast: {total_votes}")
        
        if total_votes == 0:
            print("\n📊 No votes have been cast yet.")
        else:
            print("\n" + "-"*40)
            for candidate_num, count in self.vote_counts.items():
                candidate_name = self.VALID_CANDIDATES[candidate_num]
                percentage = (count / total_votes * 100)
                
                # Create a simple bar chart
                bar_length = int(percentage / 2)  # Scale for display
                bar = "█" * bar_length
                
                print(f"{candidate_name:15} | {count:3} votes | {percentage:5.1f}% | {bar}")
            
            print("-"*40)
            print(f"\n📊 TOTAL VOTES CAST: {total_votes}")
            print(f"👥 TOTAL VOTERS: {len(self.voted_voters)}")
        
        print("="*50)
        self.logger.info(f"Results displayed - Total voters: {len(self.voted_voters)}")
    
    def save_results(self) -> None:
        """Save voting results to a formatted file."""
        self.logger.info("Attempting to save results to file")
        
        filename = f'vote_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("="*60 + "\n")
                f.write("E-VOTING SYSTEM - OFFICIAL RESULTS\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Session ID: {self.session_id}\n")
                f.write("="*60 + "\n\n")
                
                total_votes = sum(self.vote_counts.values())
                
                f.write("VOTE COUNT BY CANDIDATE:\n")
                f.write("-"*40 + "\n")
                
                for candidate_num, count in self.vote_counts.items():
                    candidate_name = self.VALID_CANDIDATES[candidate_num]
                    percentage = (count / total_votes * 100) if total_votes > 0 else 0
                    f.write(f"{candidate_name:20} : {count:4} votes ({percentage:.1f}%)\n")
                
                f.write("\n" + "-"*40 + "\n")
                f.write(f"TOTAL VOTES CAST: {total_votes}\n")
                f.write(f"UNIQUE VOTERS: {len(self.voted_voters)}\n")
                f.write("\n" + "="*60 + "\n")
                
                # Add voter list (masked for privacy)
                f.write("\nVOTER LIST (Masked for Privacy):\n")
                f.write("-"*40 + "\n")
                for voter_id in sorted(self.voted_voters)[:10]:  # Show first 10 only
                    masked_id = self._mask_voter_id(voter_id)
                    f.write(f"• {masked_id}\n")
                
                if len(self.voted_voters) > 10:
                    f.write(f"... and {len(self.voted_voters) - 10} more voters\n")
            
            self.logger.info(f"Results successfully saved to {filename}")
            print(f"\n✅ Results saved to: {filename}")
            
        except Exception as e:
            self.logger.error(f"Failed to save results: {e}", exc_info=True)
            print(f"\n❌ Error: Could not save results - {e}")
    
    def export_voter_list(self) -> None:
        """Export anonymized voter list for audit purposes."""
        filename = f'voter_list_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("E-VOTING SYSTEM - ANONYMIZED VOTER LIST\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Voters: {len(self.voted_voters)}\n")
                f.write("="*50 + "\n\n")
                
                # Export with masked IDs for privacy
                for i, voter_id in enumerate(sorted(self.voted_voters), 1):
                    masked_id = self._mask_voter_id(voter_id)
                    f.write(f"{i:4}. {masked_id}\n")
            
            self.logger.info(f"Voter list exported to {filename}")
            print(f"\n✅ Anonymized voter list saved to: {filename}")
            
        except Exception as e:
            self.logger.error(f"Failed to export voter list: {e}")
            print(f"\n❌ Error: Could not export voter list - {e}")
    
    def cleanup_old_files(self, days: int = 7) -> None:
        """
        Clean up old log and data files.
        
        Args:
            days: Delete files older than this many days
        """
        self.logger.info(f"Cleaning up files older than {days} days")
        
        try:
            current_time = datetime.now().timestamp()
            seconds_per_day = 86400
            
            for filename in os.listdir('.'):
                if filename.startswith(('vote_results_', 'voting_data', 'e_voting_')) and \
                   filename.endswith(('.txt', '.log', '.backup')):
                    
                    file_path = os.path.join('.', filename)
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > (days * seconds_per_day):
                        os.remove(file_path)
                        self.logger.info(f"Deleted old file: {filename}")
                        
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
    
    def run(self) -> None:
        """
        Main application loop with comprehensive menu system.
        """
        self.logger.info("=== E-Voting Application Started ===")
        
        # Display welcome banner
        print("\n" + "╔" + "═"*58 + "╗")
        print("║" + " "*20 + "E-VOTING SYSTEM" + " "*21 + "║")
        print("║" + " "*12 + "Secure • Reliable • Transparent" + " "*12 + "║")
        print("╚" + "═"*58 + "╝")
        print(f"\nSession ID: {self.session_id}")
        print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        while True:
            try:
                print("\n" + "-"*40)
                print("MAIN MENU")
                print("-"*40)
                print("1. 🗳️  Cast Vote")
                print("2. 📊 View Results")
                print("3. 💾 Save Results")
                print("4. 📋 Export Voter List")
                print("5. 🧹 Cleanup Old Files")
                print("6. 🚪 Exit")
                print("-"*40)
                
                choice = input("Enter your choice (1-6): ").strip()
                self.logger.debug(f"User selected menu option: {choice}")
                
                if choice == '1':
                    self.cast_vote()
                    
                elif choice == '2':
                    self.display_results()
                    
                elif choice == '3':
                    self.save_results()
                    
                elif choice == '4':
                    self.export_voter_list()
                    
                elif choice == '5':
                    days = input("Delete files older than how many days? (default: 7): ").strip()
                    days = int(days) if days.isdigit() else 7
                    self.cleanup_old_files(days)
                    print(f"\n✅ Cleanup completed for files older than {days} days.")
                    
                elif choice == '6':
                    self.logger.info("User requested application exit")
                    
                    # Auto-save before exit
                    print("\nSaving data before exit...")
                    self._save_to_file('voting_data.txt')
                    
                    print("\n" + "="*50)
                    print("Thank you for using the E-Voting System!")
                    print("Stay tuned for election results!")
                    print("="*50 + "\n")
                    break
                    
                else:
                    self.logger.warning(f"Invalid menu option selected: {choice}")
                    print("❌ Invalid choice. Please enter a number between 1 and 6.")
                    
            except KeyboardInterrupt:
                self.logger.info("Application interrupted by user")
                print("\n\n⚠️ Application interrupted.")
                
                # Attempt to save on interrupt
                print("Saving data...")
                self._save_to_file('voting_data.txt')
                
                print("\nGoodbye!")
                break
                
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}", exc_info=True)
                print(f"\n❌ An error occurred: {e}")
                print("   Please try again or restart the application.")
        
        self.logger.info("=== E-Voting Application Ended ===")


# ============================================
# APPLICATION ENTRY POINT
# ============================================

def main():
    """
    Main entry point for the e-voting application.
    Handles startup errors and configuration.
    """
    try:
        # Display version info
        print(f"\nE-Voting System v2.0")
        print(f"Python {sys.version}")
        
        # Create and run application
        app = E_Voting_System()
        app.run()
        
    except Exception as e:
        # Log any unhandled exceptions
        logger.critical(f"Unhandled exception in main: {e}", exc_info=True)
        print(f"\n❌ Critical error: {e}")
        print("   Please check the logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()