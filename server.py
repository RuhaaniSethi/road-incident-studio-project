from http.server import BaseHTTPRequestHandler, HTTPServer
import sqlite3
import os
import urllib.parse

print("LOADING SERVER CODE")
DB_NAME = "database/Road_Accidents.db"

def render_page(page_title, content_html):
    """Load base.html and insert title and content."""
    with open("templates/base.html", "r", encoding="utf-8") as f:
        base = f.read()
    base = base.replace("{{PAGE_TITLE}}", page_title)
    base = base.replace("{{PAGE_CONTENT}}", content_html)
    return base

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == "/":
            self.handle_landing_page("Home", "templates/landing_page.html")
        
        elif path == "/missionstatement":
            self.handle_level_1b_page("Our Mission", "templates/mission_statement.html")

        elif path == "/climaticconditionsummary":
            self.handle_level_2a_page("Climatic Condition Summary", "templates/level_2a.html")
        
        elif path == "/personsummary":
            self.handle_level_2b_page("Persons Summary", "templates/level_2b.html")

        elif path == "/climaticconditionfacts":
            self.handle_level_3a_page("Climatic Condition Facts", "templates/level_3a.html")
        
        elif path == "/personsfacts":
            self.handle_level_3b_page("Person Facts", "templates/level_3b.html", parsed_path)
        
        elif path.startswith("/static/"):
            self.handle_static(path)
        
        else:
            self.send_error(404, "Not found")

    def handle_level_1a_page(self, title, template_path):
        with open(template_path, "r", encoding="utf-8") as f:
            content_html = f.read()
        full_html = render_page(title, content_html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_landing_page(self, title, template_path):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT fact_title, fact_text FROM Facts")
        facts = cur.fetchall()
        conn.close()

        facts_html = ""
        for fact_title, fact_text in facts:
            facts_html += f"""
        <div class="fact-box">
            <div class="fact-number">{fact_title}</div>
            <p>{fact_text}</p>
        </div>
        """

        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()

        html = html.replace("{{FACTS}}", facts_html)
        full_html = render_page(title, html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_level_1b_page(self, title, template_path):
        conn = sqlite3.connect(DB_NAME)
        # pulling adam from personas table
        cur1 = conn.cursor()
        cur1.execute("SELECT name, age, needs, goals FROM personas WHERE name = 'Adam';")
        adam = cur1.fetchall()
       #conn.close()
    
        # formatting adam for html file
        adam_html = ""
        for name, age, needs, goals in adam:
            adam_html += f"""
        <div>
            <p>Name: {name}</p>
            <p>Age: {age}</p>
            <p>Needs: {needs}</p>
            <p>Goals: {goals}</p>
        </div>
        """
        # pulling beatrice from personas table
        cur2 = conn.cursor()    
        cur2.execute("SELECT name, age, needs, goals FROM personas WHERE name = 'Beatrice';")
        beatrice = cur2.fetchall()
       #conn.close() <- seems to be the only way this code runs

        # formatting
        beatrice_html = ""
        for name, age, needs, goals in beatrice:
            beatrice_html += f"""
        <div>
            <p>Name: {name}</p>
            <p>Age: {age}</p>
            <p>Needs: {needs}</p>
            <p>Goals: {goals}</p>
        </div>
        """
        # pulling team member a from students table
        cur3 = conn.cursor()
        cur3.execute("SELECT name, student_id FROM students WHERE name = 'Ruhaani Sethi';")
        studenta = cur3.fetchall()
       #conn.close()
 
        #formatting
        studenta_html = ""
        for name, student_id in studenta:
            studenta_html += f"""
        <div>
            <h2>Team Member A</h2>
             <p><strong>{name} </strong>{student_id}</p> 
        </div>
        """
        # pulling team member b from students table
        cur4 = conn.cursor()
        cur4.execute("SELECT name, student_id FROM students WHERE name = 'Hiruni Wijayanayaka';")
        studentb = cur4.fetchall()  
       #conn.close()

        #formatting
        studentb_html = ""
        for name, student_id in studentb:
            studentb_html += f""" 
        <div>
            <h2>Team Member B</h2>
             <p><strong>{name} </strong>{student_id}</p> 
        </div>
        """
        #injecting
        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()
        # put into html file
        html = html.replace("{{ADAM}}", adam_html)
        html = html.replace("{{BEATRICE}}", beatrice_html)
        html = html.replace("{{STUDENT_A}}", studenta_html)
        html = html.replace("{{STUDENT_B}}", studentb_html)
        # so the page shows up
        full_html = render_page(title, html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_level_2a_page(self, title, template_path):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT rsc.SURFACE_COND_DESC, COUNT(*) as crash_count
            FROM Surface_Cond_Seq scs
            JOIN Road_Surface_Cond rsc ON scs.SURFACE_COND = rsc.SURFACE_COND
            GROUP BY rsc.SURFACE_COND_DESC
            ORDER BY crash_count DESC
        """)
        surface_rows = cur.fetchall()

        cur.execute("""
            SELECT lc.COND_NAME, COUNT(*) as crash_count
            FROM Accident a
            JOIN Light_Condition lc ON a.LIGHT_CONDITION = lc.COND_ID
            GROUP BY lc.COND_NAME
            ORDER BY crash_count DESC
        """)
        light_rows = cur.fetchall()

        cur.execute("""
            SELECT ac.ATMOSPH_COND_DESC, COUNT(*) as crash_count
            FROM Atmospheric_Cond_Seq acs
            JOIN Amospheric_Cond ac ON acs.ATMOSPH_COND = ac.ATMOSPH_COND
            GROUP BY ac.ATMOSPH_COND_DESC
            ORDER BY crash_count DESC
        """)
        atmos_rows = cur.fetchall()
        conn.close()

        def build_rows(rows):
            html = ""
            for row in rows:
                html += "<tr>" + "".join(f"<td>{col}</td>" for col in row) + "</tr>"
            return html if rows else "<tr><td colspan='2'>No data available</td></tr>"

        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()

        html = html.replace("{{SURFACE_ROWS}}", build_rows(surface_rows))
        html = html.replace("{{LIGHT_ROWS}}", build_rows(light_rows))
        html = html.replace("{{ATMOS_ROWS}}", build_rows(atmos_rows))

        full_html = render_page(title, html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_level_2b_page(self, title, template_path):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        # age range count for each category
        cur.execute("""
            SELECT AGE_GROUP, COUNT(*) as age_count
            FROM Person
            GROUP BY AGE_GROUP
        """)
        age_rows = cur.fetchall()
        # road user type count
        cur.execute("""
            SELECT ru.ROAD_USER_TYPE_DESC, COUNT(*) AS person_count
            FROM Person p
            JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type
            GROUP BY ru.ROAD_USER_TYPE_DESC
            ORDER BY person_count DESC  
        """)
        type_rows = cur.fetchall()
        # injury level count 
        cur.execute("""
            SELECT inj.INJ_LEVEL_DESC, COUNT(*) AS injury_count
            FROM Person p
            JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL
            GROUP BY inj.INJ_LEVEL_DESC
            ORDER BY injury_count DESC;
        """)
        injury_rows = cur.fetchall()
        conn.close()
    
        # building rows
        def build_rows(rows):
            html = ""
            for row in rows:
                html += "<tr>" + "".join(f"<td>{col}</td>" for col in row) + "</tr>"
            return html if rows else "<tr><td colspan='2'>No data available</td></tr>"

        # inject
        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()
        # used in html file to put into website
        html = html.replace("{{AGE_ROWS}}", build_rows(age_rows))
        html = html.replace("{{TYPE_ROWS}}", build_rows(type_rows))
        html = html.replace("{{INJURY_ROWS}}", build_rows(injury_rows))
        # for the page to run?
        full_html = render_page(title, html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_level_3a_page(self, title, template_path):
        parsed_path = urllib.parse.urlparse(self.path)
        qp = urllib.parse.parse_qs(parsed_path.query)

        atmos  = qp.get("atmos",   [""])[0].strip()
        light  = qp.get("light",   [""])[0].strip()
        surface = qp.get("surface", [""])[0].strip()

        BASE_SQL = """
            SELECT 
                SUBSTR(a.ACCIDENT_DATE, 1, 4) AS year,
                a.ACCIDENT_NO,
                a.ACCIDENT_TIME,
                a.SPEED_ZONE,
                ac.ATMOSPH_COND_DESC,
                lc.COND_NAME,
                rsc.SURFACE_COND_DESC,
                COUNT(*) as crash_count
            FROM Accident a
            JOIN Atmospheric_Cond_Seq acs ON a.ACCIDENT_NO = acs.ACCIDENT_NO
            JOIN Amospheric_Cond ac ON acs.ATMOSPH_COND = ac.ATMOSPH_COND
            JOIN Light_Condition lc ON a.LIGHT_CONDITION = lc.COND_ID
            JOIN Surface_Cond_Seq scs ON a.ACCIDENT_NO = scs.ACCIDENT_NO
            JOIN Road_Surface_Cond rsc ON scs.SURFACE_COND = rsc.SURFACE_COND
        """

        conditions = []
        values = []

        if atmos:
            conditions.append("ac.ATMOSPH_COND_DESC = ?")
            values.append(atmos)
        if light:
            conditions.append("lc.COND_NAME LIKE ?")
            values.append("%" + light + "%")
        if surface:
            conditions.append("rsc.SURFACE_COND_DESC = ?")
            values.append(surface)

        if conditions:
            BASE_SQL += " WHERE " + " AND ".join(conditions)

        BASE_SQL += """
            GROUP BY year, a.ACCIDENT_NO, a.ACCIDENT_TIME, a.SPEED_ZONE, ac.ATMOSPH_COND_DESC, lc.COND_NAME, rsc.SURFACE_COND_DESC
            ORDER BY year DESC
            LIMIT 20
        """

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute(BASE_SQL, values)
        rows = cur.fetchall()
        conn.close()

        table_rows_html = ""
        for year, acc_no, time, speed_zone, atmos_desc, light_desc, surface_desc, count in rows:
            table_rows_html += f"""
            <tr>
                <td>{year}</td>
                <td>{acc_no}</td>
                <td>{time}</td>
                <td>{speed_zone}</td>
                <td>{atmos_desc}</td>
                <td>{light_desc}</td>
                <td>{surface_desc}</td>
                <td>{count:,}</td>
            </tr>
            """

        if not rows:
            table_rows_html = "<tr><td colspan='8'>No records match the selected filters.</td></tr>"

        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()

        html = html.replace("{{LEVEL3_ROWS}}", table_rows_html)
        full_html = render_page(title, html)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(full_html.encode("utf-8"))

    def handle_level_3b_page(self, title, template_path, parsed_path):
 
       # for filters
       qp = urllib.parse.parse_qs(parsed_path.query)
       age_group      = qp.get("age_group",      [""])[0].strip()
       road_user_type = qp.get("road_user_type", [""])[0].strip()
       injury_level   = qp.get("injury_level",   [""])[0].strip()
       
       # for pagination
       page = int(qp.get("page", ["1"])[0])
       rows_per_page = 28
       offset = (page - 1) * rows_per_page
       prev_page = page - 1 if page > 1 else 1
       next_page = page + 1 if page > 20 else 20
      
      # base sql for filters, generates big table from database
       BASE_SQL = """
           SELECT
               p.ACCIDENT_NO,
               p.AGE_GROUP,
               p.SEX,
               ru.ROAD_USER_TYPE_DESC,
               inj.INJ_LEVEL_DESC,
               pr.HELMET_BELT_DESC,
               ej.EJECTED_DESC
           FROM Person p
           JOIN Road_User   ru  ON p.Road_User_type   = ru.Road_User_type
           JOIN Injury      inj ON p.INJ_LEVEL        = inj.INJ_LEVEL
           JOIN Helmet_belt pr  ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN
           JOIN Ejection    ej  ON p.EJECTED_CODE     = ej.EJECTED_CODE
       """
 
       # filters, has all combos just in case, with if statements
       # cur. is for the query and filters
       # cur_count, although originally to display no of records query finds, is for total pages which helps pagination
       conn = sqlite3.connect(DB_NAME)
       cur  = conn.cursor()
       cur_count = conn.cursor()
       # "" = empty, no filter chosen
       # NO FILTERS
       if age_group == "" and road_user_type == "" and injury_level == "":
            cur.execute(BASE_SQL + " ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE")

        # AGE ONLY
       elif age_group != "" and road_user_type == "" and injury_level == "":
            cur.execute(BASE_SQL + " WHERE p.AGE_GROUP = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (age_group, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE p.AGE_GROUP = ?", (age_group,))

        # ROAD USER ONLY
       elif  road_user_type != "" and age_group == "" and injury_level == "":
            cur.execute(BASE_SQL + " WHERE ru.ROAD_USER_TYPE_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (road_user_type, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE ru.ROAD_USER_TYPE_DESC = ?", (road_user_type,))

        # INJURY ONLY
       elif age_group == "" and road_user_type == "" and injury_level != "":
            cur.execute(BASE_SQL + " WHERE inj.INJ_LEVEL_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (injury_level, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE inj.INJ_LEVEL_DESC = ?", (injury_level,))

        # AGE + ROAD USER
       elif age_group != "" and road_user_type != "" and injury_level == "":
            cur.execute(BASE_SQL + " WHERE p.AGE_GROUP = ? AND ru.ROAD_USER_TYPE_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (age_group, road_user_type, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE p.AGE_GROUP = ? AND ru.ROAD_USER_TYPE_DESC = ?", (age_group, road_user_type))

        # AGE + INJURY
       elif age_group != "" and road_user_type == "" and injury_level != "":
            cur.execute(BASE_SQL + " WHERE p.AGE_GROUP = ? AND inj.INJ_LEVEL_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (age_group, injury_level, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE p.AGE_GROUP = ? AND inj.INJ_LEVEL_DESC = ?", (age_group, injury_level))

        # ROAD USER + INJURY
       elif age_group == "" and road_user_type != "" and injury_level != "":
            cur.execute(BASE_SQL + " WHERE ru.ROAD_USER_TYPE_DESC = ? AND inj.INJ_LEVEL_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (road_user_type, injury_level, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE ru.ROAD_USER_TYPE_DESC = ? AND inj.INJ_LEVEL_DESC = ?", (road_user_type, injury_level))

        # ALL THREE
       elif age_group != "" and road_user_type != "" and injury_level != "":
            cur.execute(BASE_SQL + " WHERE p.AGE_GROUP = ? AND ru.ROAD_USER_TYPE_DESC = ? AND inj.INJ_LEVEL_DESC = ? ORDER BY p.ACCIDENT_NO LIMIT ? OFFSET ?", (age_group, road_user_type, injury_level, rows_per_page, offset))
            cur_count.execute("SELECT COUNT(*) FROM Person p JOIN Road_User ru ON p.Road_User_type = ru.Road_User_type JOIN Injury inj ON p.INJ_LEVEL = inj.INJ_LEVEL JOIN Helmet_belt pr ON p.HELMET_BELT_WORN = pr.HELMET_BELT_WORN JOIN Ejection ej ON p.EJECTED_CODE = ej.EJECTED_CODE WHERE p.AGE_GROUP = ? AND ru.ROAD_USER_TYPE_DESC = ? AND inj.INJ_LEVEL_DESC = ?", (age_group, road_user_type, injury_level))
    
       # collecting data from queries
       data_rows = cur.fetchall()
       total = cur_count.fetchone()[0]
       total_pages = (total + rows_per_page - 1) // rows_per_page  # rounds up
       conn.close()
 
       # 4. build table rows HTML
       if data_rows:
           table_rows_html = ""
           for row in data_rows:
               table_rows_html += "<tr>" + "".join(f"<td>{col}</td>" for col in row) + "</tr>"
       else:
           table_rows_html = "<tr><td colspan='6'>No records match the selected filters.</td></tr>"
        
       # this is so the pagination links dont lose the filters once you click next
       # & -> chain multiple parameters together in a url
       # {urllib.parse} -> helps to encode filters into url
       filter_qs = ""
       if age_group:
           filter_qs += f"&age_group={urllib.parse.quote(age_group)}"
       if road_user_type:
           filter_qs += f"&road_user_type={urllib.parse.quote(road_user_type)}"
       if injury_level:
           filter_qs += f"&injury_level={urllib.parse.quote(injury_level)}"
 
       # inject into template
       with open(template_path, "r", encoding="utf-8") as f:
           html = f.read()
 
       html = html.replace("{{TABLE_ROWS}}",   table_rows_html)
       html = html.replace("{{RECORD_COUNT}}", str(len(data_rows)))
       html = html.replace("{{PREV_PAGE}}", str(prev_page))
       html = html.replace("{{TOTAL_PAGES}}", str(total_pages))
       html = html.replace("{{NEXT_PAGE}}", str(next_page))
       html = html.replace("{{FILTER_QS}}", filter_qs)
 
       full_html = render_page(title, html)
       self.send_response(200)
       self.send_header("Content-type", "text/html; charset=utf-8")
       self.end_headers()
       self.wfile.write(full_html.encode("utf-8"))

    def handle_static(self, path):
        file_path = path.lstrip("/")
        if os.path.isfile(file_path):
            if file_path.endswith(".css"):
                content_type = "text/css"
            elif file_path.endswith(".png"):
                content_type = "image/png"
            elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
                content_type = "image/jpeg"
            else:
                content_type = "application/octet-stream"

            with open(file_path, "rb") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-type", content_type)
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, "Static file not found")


def run():
    server_address = ("", 8000)
    httpd = HTTPServer(server_address, RequestHandler)
    print("Server running at http://localhost:8000")
    httpd.serve_forever()


if __name__ == "__main__":
    run()