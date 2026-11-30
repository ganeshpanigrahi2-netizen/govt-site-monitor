import datetime
import os
import time
import requests
# 15 Verified Government Verification Portals
SITES = [
    {
        "country": "PHL",
        "task": "verify_with_source_phl_ibig",
        "name": "Pag-IBIG Fund",
        "url": (
            "https://www.pagibigfundservices.com/virtualpagibig/OPF.aspx?PT=MC"
        ),
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_driving_license",
        "name": "LTO Portal",
        "url": "https://portal.lto.gov.ph/ords/f?p=1200:HOME::",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_business_name_search",
        "name": "DTI BNRS",
        "url": "https://bnrs.dti.gov.ph/search",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_prc",
        "name": "PRC Licensure",
        "url": "https://verification.prc.gov.ph/",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_sec",
        "name": "SEC Philippines",
        "url": "https://checkwithsec.sec.gov.ph/",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_sss",
        "name": "SSS Employer",
        "url": (
            "https://employer.sss.gov.ph/employer/rcscsp/pages/csp_web_index.jsp"
        ),
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_umid_sss",
        "name": "SSS Member / UMID",
        "url": "https://member.sss.gov.ph/members/",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_tin",
        "name": "BIR TIN (ORUS)",
        "url": "https://orus.bir.gov.ph/",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_philsys",
        "name": "PhilSys PSA eVerify",
        "url": "https://verify.philsys.gov.ph/",
    },
    {
        "country": "PHL",
        "task": "verify_with_source_phl_nbi",
        "name": "NBI Clearance",
        "url": "https://clearance.nbi.gov.ph/",
    },
    {
        "country": "IDN",
        "task": "verify_with_source_idn_nib",
        "name": "OSS RBA Business",
        "url": "https://oss.go.id/",
    },
    {
        "country": "IDN",
        "task": "verify_with_source_idn_skk",
        "name": "AHU Online Legal",
        "url": "https://ahu.go.id/",
    },
    {
        "country": "IDN",
        "task": "verify_with_source_idn_ktp",
        "name": "Dukcapil Identity",
        "url": "https://dukcapil.kemendagri.go.id/",
    },
    {
        "country": "IDN",
        "task": "verify_with_source_idn_npwp",
        "name": "DJP Online Tax",
        "url": "https://djponline.pajak.go.id/",
    },
    {
        "country": "IDN",
        "task": "verify_with_source_idn_court_record_check",
        "name": "Mahkamah Agung",
        "url": "https://putusan3.mahkamahagung.go.id/",
    },
]
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
        " like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "sec-ch-ua": (
        '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"'
    ),
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "none",
    "Connection": "keep-alive",
}
MAINTENANCE_PHRASES = [
    "down for maintenance",
    "under maintenance",
    "scheduled maintenance",
    "system maintenance",
    "currently undergoing maintenance",
    "site is temporarily down",
    "pemeliharaan sistem",
    "sedang dalam pemeliharaan",
]
def check_site(site):
  start = time.time()
  try:
    res = requests.get(
        site["url"], headers=HEADERS, timeout=25, allow_redirects=True
    )
    latency = round((time.time() - start) * 1000)
    code = res.status_code
    body = res.text.lower()
    # 1. First check if response explicitly announces maintenance (regardless of HTTP status code)
    if any(phrase in body for phrase in MAINTENANCE_PHRASES):
      return "MAINTENANCE", code, latency
    # 2. If status is HTTP 200, the portal server is UP and responding
    if code == 200:
      return "ACTIVE", code, latency
    # 3. If HTTP 403 without maintenance text, server is online but shielded by WAF/Cloudflare
    elif code == 403:
      return "REFUSED_BOT_PROTECT", code, latency
    # 4. Standard outages or server errors (500, 502, 504)
    else:
      return "INACTIVE", code, latency
  except Exception:
    latency = round((time.time() - start) * 1000)
    return "INACTIVE", "TIMEOUT/ERR", latency
def main():
  now_ist = (
      datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
  ).strftime("%Y-%m-%d %H:%M IST")
  print(f"--- Running 30-Min Availability Check at {now_ist} ---")
  csv_file = "latest_status.csv"
  with open(csv_file, "w") as f:
    f.write(
        "Timestamp_IST,Country,Task_Key,Portal_Name,Target_URL,Status,HTTP_Code,Latency_ms\n"
    )
    for site in SITES:
      status, code, latency = check_site(site)
      print(f"[{site['country']}] {site['name']}: {status} ({code}) - {latency}ms")
      f.write(
          f'"{now_ist}","{site["country"]}","{site["task"]}","{site["name"]}","{site["url"]}","{status}","{code}",{latency}\n'
      )
if __name__ == "__main__":
  main()
