import sys
import datetime
import time
import re
import subprocess

def curl_to_headers(curl_file: str):
    """
    Extract headers from a curl command and return them in headers.txt format.
    """
    with open(curl_file, "r", encoding="utf-8") as curl:
        curl_command = curl.read()
    # Match -H "Header: value" (handles ^ escaping and quotes from Windows cmd)
    url_match = re.search(r'curl\s+\^?"([^"\s]+)"', curl_command)
    url = url_match.group(1) if url_match else None

    pattern = re.compile(r'-H\s+\^?"([^"]+)"\^?')
    headers = pattern.findall(curl_command)

    # Clean and normalize
    cleaned_headers = []
    for header in headers:
        # Fix weird escaping like ^\^"
        header = header.replace('^\\^"', '"').replace('^"', '"').strip()
        cleaned_headers.append(header)

    return "\n".join(cleaned_headers), url


def iso_to_unix(iso_str: str) -> int:
    """Convert ISO8601 date string to Unix timestamp (seconds)."""
    try:
        dt = datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return int(dt.timestamp())
    except Exception:
        return 0  # session cookie (no expiry)

def convert_to_netscape(infile: str, output_file: str):
        with open(infile, "r", encoding="utf-8") as f:
           lines = [line.strip() for line in f if line.strip()]
        with open(output_file, "w", encoding="utf-8") as out:
            out.write("# Netscape HTTP Cookie File\n")
            for line in lines:
                parts = line.split("\t")

                if len(parts) < 5:
                    continue  # skip malformed rows

                # Parse fields from your input format
                name = parts[0]
                value = parts[1]
                domain = parts[2]
                path = parts[3]
                expiry_iso = parts[4]

                expiry = iso_to_unix(expiry_iso)

                # Force leading dot so yt-dlp/curl accept subdomains
                domain_out = domain if domain.startswith(".") else f".{domain}"

                # Write in Netscape format: domain, includeSubdomains, path, secure, expiry, name, value
                out.write(
                    f"{domain_out}\tTRUE\t{path}\tFALSE\t{expiry}\t{name}\t{value}\n"
                )

if __name__ == "__main__":

        cook_infile= "raw_cookies.txt"
        cook_outfile='cookies.txt'

        head_infile = "raw_headers.txt"
        head_outfile = "headers.txt"

        output_video = "yl_dlp_video.mp4"


        print("copy the cookies here...")
        time.sleep(1)
        subprocess.run(["notepad.exe", cook_infile])
        convert_to_netscape(cook_infile, cook_outfile)
        print(f"✅ cookies extracted to {cook_outfile}")


        print("copy the curl here...")
        time.sleep(1)
        subprocess.run(["notepad.exe", head_infile])

        headers_txt, url = curl_to_headers(head_infile)
        # Original URL with carets
        # Remove all carets
        url = url.replace("^", "")

        with open(head_outfile, "w", encoding="utf-8") as f:
            f.write(headers_txt)

        print(f"✅ Headers extracted to {head_outfile}")

        with open(head_outfile, "r", encoding="utf-8") as f:
            headers_lines = [line.strip().replace("^", "") for line in f if line.strip()]

        cmd = ["yt-dlp", url, "--cookies", cook_outfile, "-o", output_video]

        # Append each header
        for h in headers_lines:
            cmd += ["--add-header", h]

        print("👉 Running:", " ".join(cmd))
        subprocess.run(cmd)


        

