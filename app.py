from flask import Flask, render_template, Response, jsonify, request
import camera as camera_module
import mysql.connector

app = Flask(__name__)


# MYSQL DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="Hariii143@",
        database="Smartdrives"
    )


# HOME DASHBOARD
@app.route('/')
def home():
    return render_template('index.html')


# START CAMERA
@app.route('/start_camera', methods=['POST'])
def start_camera_route():
    try:
        if camera_module.start_camera():
            return jsonify({
                "success": True,
                "message": "Camera started"
            })

        return jsonify({
            "success": False,
            "message": "Camera could not be started"
        }), 500

    except Exception as error:
        print("CAMERA ERROR:", error)
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# STOP CAMERA
@app.route('/stop_camera', methods=['POST'])
def stop_camera_route():
    try:
        camera_module.stop_camera()

        return jsonify({
            "success": True,
            "message": "Camera stopped"
        })

    except Exception as error:
        print("STOP CAMERA ERROR:", error)
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# CAMERA VIDEO FEED
@app.route('/video_feed')
def video_feed():
    return Response(
        camera_module.generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# DROWSINESS STATUS
@app.route('/drowsy_status', methods=['GET'])
def get_drowsy_status():

    status = getattr(camera_module, 'drowsy_status', 'NORMAL')

    return jsonify({
        "status": str(status).upper()
    })


# SAVE EMERGENCY CONTACT
@app.route('/save_contact', methods=['POST'])
def save_contact():
    print("SAVE CONTACT API CALLED")

    connection = None
    cursor = None

    try:
        data = request.get_json(silent=True) or {}

        contact_name = str(data.get('contact_name', '')).strip()
        phone_number = str(data.get('phone_number', '')).strip()

        if not contact_name or not phone_number:
            return jsonify({
                "success": False,
                "message": "Please enter all details"
            }), 400

        if not phone_number.isdigit() or len(phone_number) != 10:
            return jsonify({
                "success": False,
                "message": "Enter a valid 10-digit phone number"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO emergency_contacts
            (user_id, contact_name, phone_number)
            VALUES (%s, %s, %s)
            """,
            (1, contact_name, phone_number)
        )

        connection.commit()

        print("CONTACT SAVED SUCCESSFULLY")

        return jsonify({
            "success": True,
            "message": "Emergency contact saved successfully"
        })

    except mysql.connector.Error as error:
        print("MYSQL ERROR:", error)

        return jsonify({
            "success": False,
            "message": "Database error: " + str(error)
        }), 500

    except Exception as error:
        print("ERROR:", error)

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# GET SAVED EMERGENCY CONTACTS
@app.route('/get_contacts', methods=['GET'])
def get_contacts():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, contact_name, phone_number
            FROM emergency_contacts
            WHERE user_id = %s
            ORDER BY id DESC
            """,
            (1,)
        )

        contacts = cursor.fetchall()

        return jsonify({
            "success": True,
            "contacts": contacts
        })

    except Exception as error:
        print("GET CONTACTS ERROR:", error)

        return jsonify({
            "success": False,
            "message": str(error),
            "contacts": []
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
# TEST API
@app.route('/test_api', methods=['GET'])
def test_api():
    return jsonify({
        "success": True,
        "message": "Flask API Working"
    })

# RUN FLASK
# RUN FLASK
if __name__ == "__main__":

    print("RUNNING FILE:", __file__)
    print("REGISTERED URLS:")

    for rule in app.url_map.iter_rules():
        print(rule)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )
    