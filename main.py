from fastapi import FastAPI, HTTPException, Query
from stdnum import iban, eu
from faker import Faker
import random

app = FastAPI(
    title="Global Finance Validator & Generator",
    description="Enterprise-grade validation and generation of financial data (IBAN, VAT). Supports 30+ countries.",
    version="2.0.0"
)

COUNTRY_LOCALES = {
    "PL": "pl_PL",
    "DE": "de_DE",
    "GB": "en_GB",
    "FR": "fr_FR",
    "IT": "it_IT",
    "ES": "es_ES",
    "NL": "nl_NL",
    "BE": "fr_BE",
    "AT": "de_AT",
    "CH": "de_CH",
    "PT": "pt_PT",
    "IE": "en_IE",
    "SE": "sv_SE",
    "NO": "no_NO",
    "FI": "fi_FI",
    "DK": "da_DK",
    "CZ": "cs_CZ",
    "SK": "sk_SK",
    "HU": "hu_HU",
    "RO": "ro_RO",
    "BG": "bg_BG",
    "HR": "hr_HR",
    "SI": "sl_SI",
    "EE": "et_EE",
    "LV": "lv_LV",
    "LT": "lt_LT",
    "GR": "el_GR",
    "UA": "uk_UA",
    "TR": "tr_TR",
    "SA": "ar_SA",
    "AE": "ar_AE",
    "IL": "he_IL",
    "BR": "pt_BR",
    "MT": "en_MT",
}

@app.get("/validate/iban")
def validate_iban(number: str = Query(..., description="IBAN number to validate")):
    try:
        compact_number = number.replace(" ", "").upper()
        is_valid = iban.is_valid(compact_number)
        
        if is_valid:
            return {
                "valid": True,
                "formatted": iban.format(compact_number),
                "country": compact_number[:2],
                "message": "IBAN is valid."
            }
        else:
            return {"valid": False, "message": "Invalid checksum or format."}
    except Exception as e:
        return {"valid": False, "message": str(e)}

@app.get("/validate/vat")
def validate_vat(number: str = Query(..., description="VAT number (e.g. PL1234567890)")):
    try:
        is_valid = eu.vat.is_valid(number)
        return {
            "valid": is_valid,
            "compact": eu.vat.compact(number) if is_valid else number,
            "message": "Valid VAT structure" if is_valid else "Invalid structure"
        }
    except Exception as e:
        return {"valid": False, "message": str(e)}

@app.get("/generate/fake-iban")
def generate_fake_iban(country_code: str = Query("PL", min_length=2, max_length=2, description="Country Code (PL, DE, GB, FR...)")):
    code = country_code.upper()
    
    if code not in COUNTRY_LOCALES:
        supported = list(COUNTRY_LOCALES.keys())
        raise HTTPException(status_code=400, detail=f"Country '{code}' not supported. Supported countries: {supported}")

    try:
        fake = Faker(COUNTRY_LOCALES[code])
        generated_iban = fake.iban()
        
        return {
            "iban": generated_iban,
            "country": code,
            "formatted": iban.format(generated_iban),
            "bban": generated_iban[4:]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed for {code}: {str(e)}")

@app.get("/")
def home():
    return {"status": "Active", "version": "PRO", "docs_url": "/docs"}