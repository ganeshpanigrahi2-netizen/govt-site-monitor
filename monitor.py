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
    "Connection": "keep-alive",
}


def check_site(site):
  start = time.time()
  try:
    res = requests.get(
        site["url"], headers=HEADERS, timeout=25, allow_redirects=True
    )
    latency = round((time.time() - start) * 1000)
    code = res.status_code

    if code == 200:
      # If HTTP 200 OK, the web server is UP and responding normally
      return "ACTIVE", code, latency
    elif code == 403:
      # Server is online, but WAF / Cloudflare rejected runner IP
      return "REFUSED_BOT_PROTECT", code, latency
    else:
      return "INACTIVE", code, latency
  except Exception:
    latency = round((time.time() - start) * 1000)
    return "INACTIVE", "TIMEOUT/ERR", latency


def main():
  # Accurate Indian Standard Time (IST = UTC + 5:30)
  now_ist = (
      datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
  ).strftime("%Y-%m-%d %H:%M IST")
  print(f"--- Running 30-Min Availability Check at {now_ist} ---")

  csv_file = "latest_status.csv"

  # Overwrite with current real-time snapshot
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
