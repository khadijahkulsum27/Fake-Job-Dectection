from engines.digital_identity.input_validator import validate_input
from engines.digital_identity.website_verifier import verify_website
from engines.digital_identity.ssl_verifier import verify_ssl
from engines.digital_identity.email_verifier import verify_email
from engines.digital_identity.whois_verifier import verify_whois
from engines.digital_identity.domain_matcher import match_domains
from engines.digital_identity.identity_scorer import calculate_identity_score
from engines.digital_identity.explanation_generator import generate_explanation

from utils.response_builder import create_engine_response

from utils.constants import (
    ENGINE_DIGITAL_IDENTITY,
    STATUS_SUCCESS,
    STATUS_FAILED,
    RISK_HIGH
)


def digital_identity_engine(job_data):
    """
    Executes the complete Digital Identity Verification Engine.

    Parameters:
        job_data (dict): Job information containing:
            - company_name
            - website
            - email
            - job_title

    Returns:
        dict: Final engine response
    """

    result = create_engine_response(
        ENGINE_DIGITAL_IDENTITY
    )

    try:

        # -------------------------------
        # Step 1: Input Validation
        # -------------------------------
        validation_result = validate_input(job_data)

        if validation_result["status"] != STATUS_SUCCESS:
            return validation_result

        website = validation_result["data"]["website"]
        email = validation_result["data"]["email"]

        # -------------------------------
        # Step 2: Website Verification
        # -------------------------------
        website_result = verify_website(website)

        # -------------------------------
        # Step 3: SSL Verification
        # -------------------------------
        ssl_result = verify_ssl(website)

        # -------------------------------
        # Step 4: Email Verification
        # -------------------------------
        email_result = verify_email(
            email,
            website
        )

        # -------------------------------
        # Step 5: WHOIS Verification
        # -------------------------------
        whois_result = verify_whois(website)

        # -------------------------------
        # Step 6: Domain Matching
        # -------------------------------
        domain_result = match_domains(
            email,
            website
        )

        # -------------------------------
        # Step 7: Identity Score
        # -------------------------------
        score_result = calculate_identity_score(
            website_result,
            ssl_result,
            email_result,
            whois_result,
            domain_result
        )

        # -------------------------------
        # Step 8: Explanation Generator
        # -------------------------------
        explanation_result = generate_explanation(
            website_result,
            ssl_result,
            email_result,
            whois_result,
            domain_result,
            score_result
        )

        # -------------------------------
        # Final Response
        # -------------------------------
        result["status"] = STATUS_SUCCESS
        result["score"] = score_result["score"]
        result["risk"] = score_result["risk"]

        result["data"] = {

            "input_validation": validation_result,

            "website_verification": website_result,

            "ssl_verification": ssl_result,

            "email_verification": email_result,

            "whois_verification": whois_result,

            "domain_matching": domain_result,

            "identity_score": score_result,

            "explanation": explanation_result
        }

        result["remarks"].append(
            "Digital Identity Verification completed successfully."
        )

    except Exception as e:

        result["status"] = STATUS_FAILED
        result["risk"] = RISK_HIGH

        result["errors"].append(
            str(e)
        )

    return result