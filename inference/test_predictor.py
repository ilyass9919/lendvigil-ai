import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from inference.predictor import predict_loan_default, validate_input

class TestLoanPredictor(unittest.TestCase):

    def setUp(self):
        """Define a valid base case to use in tests"""
        self.valid_input = {
            "person_age": 30,
            "person_income": 85000,
            "person_emp_exp": 5,
            "person_home_ownership": "RENT",
            "loan_amnt": 15000,
            "loan_intent": "MEDICAL",
            "loan_percent_income": 0.18,
            "credit_score": 650,
            "previous_loan_defaults_on_file": "No"
        }

    def test_valid_prediction(self):
        """Test if a standard valid input returns a decision"""
        result = predict_loan_default(self.valid_input)
        self.assertIn("loan_decision", result)
        self.assertIn("default_probability", result)
        self.assertIn(result["loan_decision"], ["Approved", "Rejected"])


    def test_high_risk_scenario(self):
        """Test a scenario that should definitely be rejected"""
        risky_input = self.valid_input.copy()
        
        # extreme risk factors
        risky_input["credit_score"] = 300             # Deep Subprime
        risky_input["previous_loan_defaults_on_file"] = "Yes" 
        risky_input["person_income"] = 10000          # Very low income
        risky_input["loan_amnt"] = 9000               # 90% Debt-to-Income
        risky_input["loan_percent_income"] = 0.9      
        
        result = predict_loan_default(risky_input)
        
        print(f"\nTEST DEBUG: Received Prob: {result['default_probability']} | Decision: {result['loan_decision']}")
        
        self.assertEqual(result["loan_decision"].strip(), "Rejected")

    def test_missing_field(self):
        """Test if the validator catches missing fields"""
        incomplete_data = self.valid_input.copy()
        del incomplete_data["person_income"]  # Remove income
        
        errors = validate_input(incomplete_data)
        self.assertTrue(any("Missing field: person_income" in e for e in errors))

    def test_invalid_category(self):
        """Test if the validator catches invalid categorical options"""
        bad_category_data = self.valid_input.copy()
        bad_category_data["loan_intent"] = "BUYING_A_ZOO"  # Not a valid intent
        
        errors = validate_input(bad_category_data)
        self.assertTrue(any("Invalid value for loan_intent" in e for e in errors))

    def test_invalid_data_type(self):
        """Test if the validator catches text in numeric fields"""
        bad_type_data = self.valid_input.copy()
        bad_type_data["person_age"] = "Thirty" 
        
        errors = validate_input(bad_type_data)
        self.assertTrue(any("Invalid type" in e for e in errors))

if __name__ == '__main__':
    unittest.main()
