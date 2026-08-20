from utils.response_builder import create_engine_response

from utils.constants import (
    ENGINE_SALARY_CONSISTENCY_ANALYZER,
    STATUS_SUCCESS,
    STATUS_FAILED,
    RISK_LOW,
    RISK_MEDIUM,
    RISK_HIGH,
    SALARY_NORMAL,
    SALARY_UNUSUAL,
    SALARY_HIGHLY_UNUSUAL,
    SALARY_UNKNOWN
)

from data.salary_reference import SALARY_REFERENCE


def analyze_salary_consistency(
    job_title,
    salary,
    experience_level="fresher"
):
    """
    Compares the offered salary with the reference salary
    range for the advertised job role.

    Parameters:
        job_title (str): Advertised job role
        salary (float): Offered annual salary
        experience_level (str): Experience category

    Returns:
        dict: Standard engine response
    """

    result = create_engine_response(
        ENGINE_SALARY_CONSISTENCY_ANALYZER
    )

    try:

        # =================================================
        # INPUT VALIDATION
        # =================================================

        if not isinstance(job_title, str):

            result["status"] = STATUS_FAILED
            result["risk"] = RISK_HIGH

            result["errors"].append(
                "Job title must be provided as text."
            )

            return result

        if not job_title.strip():

            result["status"] = STATUS_FAILED
            result["risk"] = RISK_HIGH

            result["errors"].append(
                "Job title cannot be empty."
            )

            return result

        if not isinstance(salary, (int, float)):

            result["status"] = STATUS_FAILED
            result["risk"] = RISK_HIGH

            result["errors"].append(
                "Salary must be provided as a numeric value."
            )

            return result

        if salary <= 0:

            result["status"] = STATUS_FAILED
            result["risk"] = RISK_HIGH

            result["errors"].append(
                "Salary must be greater than zero."
            )

            return result

        # =================================================
        # NORMALIZE INPUT
        # =================================================

        normalized_title = (
            job_title
            .lower()
            .strip()
        )

        normalized_experience = (
            str(experience_level)
            .lower()
            .strip()
        )

        # =================================================
        # FIND JOB ROLE
        # =================================================

        if normalized_title not in SALARY_REFERENCE:

            result["status"] = STATUS_SUCCESS
            result["risk"] = RISK_MEDIUM

            result["data"] = {
                "job_title": job_title,
                "salary": salary,
                "experience_level": normalized_experience,
                "salary_status": SALARY_UNKNOWN,
                "reference_range": None
            }

            result["remarks"].append(
                "No salary reference data was found for this job role."
            )

            return result

        role_reference = SALARY_REFERENCE[
            normalized_title
        ]

        # =================================================
        # FIND EXPERIENCE LEVEL
        # =================================================

        if normalized_experience not in role_reference:

            result["status"] = STATUS_SUCCESS
            result["risk"] = RISK_MEDIUM

            result["data"] = {
                "job_title": job_title,
                "salary": salary,
                "experience_level": normalized_experience,
                "salary_status": SALARY_UNKNOWN,
                "reference_range": None
            }

            result["remarks"].append(
                "No salary reference data was found for the specified experience level."
            )

            return result

        # =================================================
        # GET REFERENCE RANGE
        # =================================================

        minimum_salary, maximum_salary = (
            role_reference[
                normalized_experience
            ]
        )

        # =================================================
        # COMPARE SALARY
        # =================================================

        reference_range = {
            "minimum": minimum_salary,
            "maximum": maximum_salary
        }

        # Within normal range
        if minimum_salary <= salary <= maximum_salary:

            salary_status = SALARY_NORMAL
            risk = RISK_LOW

            result["remarks"].append(
                "Offered salary is within the configured reference range."
            )

        # Moderately above reference range
        elif salary <= maximum_salary * 1.5:

            salary_status = SALARY_UNUSUAL
            risk = RISK_MEDIUM

            result["remarks"].append(
                "Offered salary is above the configured reference range."
            )

        # Significantly above reference range
        else:

            salary_status = SALARY_HIGHLY_UNUSUAL
            risk = RISK_HIGH

            result["remarks"].append(
                "Offered salary is significantly above the configured reference range."
            )

        # =================================================
        # FINAL RESPONSE
        # =================================================

        result["status"] = STATUS_SUCCESS
        result["risk"] = risk

        result["data"] = {
            "job_title": job_title,
            "salary": salary,
            "experience_level": normalized_experience,
            "salary_status": salary_status,
            "reference_range": reference_range
        }

    except Exception as e:

        result["status"] = STATUS_FAILED
        result["risk"] = RISK_HIGH

        result["errors"].append(
            str(e)
        )

    return result