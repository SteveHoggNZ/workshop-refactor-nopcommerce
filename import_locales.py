#!/usr/bin/env python3
"""Import locale resources from defaultResources.nopres.xml into the database."""
import subprocess
import xml.etree.ElementTree as ET
import tempfile
import os

def run_sql(sql):
    cmd = [
        "docker", "exec", "-i", "nopcommerce_mssql_server",
        "/opt/mssql-tools18/bin/sqlcmd",
        "-S", "localhost", "-U", "sa", "-P", "nopCommerce_db_password",
        "-C", "-d", "nopcommerce"
    ]
    result = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"SQL ERROR: {result.stderr[:500]}")
        return False
    return True

# Extract the XML from the container
print("Extracting locale resources XML...")
result = subprocess.run(
    ["docker", "exec", "nopcommerce", "cat", "/app/App_Data/Localization/defaultResources.nopres.xml"],
    capture_output=True, text=True
)
xml_content = result.stdout

# Parse the XML
root = ET.fromstring(xml_content)
resources = []
for elem in root.findall("LocaleResource"):
    name = elem.get("Name", "")
    value_elem = elem.find("Value")
    value = value_elem.text if value_elem is not None and value_elem.text else ""
    if name:
        resources.append((name, value))

print(f"Found {len(resources)} locale resources in XML")

# Get language ID
result = subprocess.run(
    ["docker", "exec", "nopcommerce_mssql_server",
     "/opt/mssql-tools18/bin/sqlcmd",
     "-S", "localhost", "-U", "sa", "-P", "nopCommerce_db_password",
     "-C", "-d", "nopcommerce", "-Q", "SELECT TOP 1 Id FROM [Language]", "-h", "-1", "-W"],
    capture_output=True, text=True
)
lang_id = result.stdout.strip().split("\n")[0].strip()
print(f"Language ID: {lang_id}")

# Insert in batches
batch_size = 100
total = len(resources)
inserted = 0
skipped = 0

for i in range(0, total, batch_size):
    batch = resources[i:i+batch_size]
    sql_parts = []
    for name, value in batch:
        # Escape single quotes for SQL
        safe_name = name.replace("'", "''")
        safe_value = value.replace("'", "''")
        sql_parts.append(f"""
IF NOT EXISTS (SELECT 1 FROM LocaleStringResource WHERE ResourceName = N'{safe_name}' AND LanguageId = {lang_id})
    INSERT INTO LocaleStringResource (ResourceName, ResourceValue, LanguageId)
    VALUES (N'{safe_name}', N'{safe_value}', {lang_id});
""")
    
    sql = "\n".join(sql_parts)
    if run_sql(sql):
        inserted += len(batch)
    else:
        print(f"Failed at batch starting at index {i}")
        # Try individual inserts for this batch
        for name, value in batch:
            safe_name = name.replace("'", "''")
            safe_value = value.replace("'", "''")
            single_sql = f"""
IF NOT EXISTS (SELECT 1 FROM LocaleStringResource WHERE ResourceName = N'{safe_name}' AND LanguageId = {lang_id})
    INSERT INTO LocaleStringResource (ResourceName, ResourceValue, LanguageId)
    VALUES (N'{safe_name}', N'{safe_value}', {lang_id});
"""
            if run_sql(single_sql):
                inserted += 1
            else:
                skipped += 1
                print(f"  Skipped: {name}")
    
    if (i + batch_size) % 500 == 0 or i + batch_size >= total:
        print(f"  Progress: {min(i + batch_size, total)}/{total}")

print(f"\nDone! Inserted/updated: {inserted}, Skipped: {skipped}")

# Verify
result = subprocess.run(
    ["docker", "exec", "nopcommerce_mssql_server",
     "/opt/mssql-tools18/bin/sqlcmd",
     "-S", "localhost", "-U", "sa", "-P", "nopCommerce_db_password",
     "-C", "-d", "nopcommerce", "-Q", 
     "SELECT COUNT(*) FROM LocaleStringResource", "-W"],
    capture_output=True, text=True
)
print(f"Total resources in DB: {result.stdout.strip()}")
