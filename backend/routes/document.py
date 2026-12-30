import os

from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from services.ocr import extract_text
from services.medical_parser import extract_medical_information

from models.document import Document
from models.document_medicine import DocumentMedicine

from database.db import db


document_bp = Blueprint(
    "document",
    __name__
)


UPLOAD_FOLDER = "uploads"

ALLOWED_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "pdf"
}


def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(
            ".",
            1
        )[1].lower() in ALLOWED_EXTENSIONS
    )


@document_bp.route(
    "/upload-document",
    methods=["POST"]
)
@jwt_required()
def upload_document():

    if "file" not in request.files:

        return {
            "status": "error",
            "message": "No file provided"
        }, 400

    file = request.files["file"]

    if file.filename == "":

        return {
            "status": "error",
            "message": "No file selected"
        }, 400

    if not allowed_file(file.filename):

        return {
            "status": "error",
            "message":
                "Only JPG, JPEG, PNG and PDF files are allowed"
        }, 400

    user_id = get_jwt_identity()

    filename = secure_filename(
        file.filename
    )

    user_folder = os.path.join(
        UPLOAD_FOLDER,
        str(user_id)
    )

    os.makedirs(
        user_folder,
        exist_ok=True
    )

    file_path = os.path.join(
        user_folder,
        filename
    )

    file.save(file_path)

    return {
        "status": "success",
        "message":
            "Document uploaded successfully",
        "filename": filename,
        "user_id": user_id
    }, 201


@document_bp.route(
    "/process-document",
    methods=["POST"]
)
@jwt_required()
def process_document():

    user_id = get_jwt_identity()

    filename = request.form.get(
        "filename"
    )

    if not filename:

        return {
            "status": "error",
            "message": "Filename is required"
        }, 400

    filename = secure_filename(
        filename
    )

    file_path = os.path.join(
        UPLOAD_FOLDER,
        str(user_id),
        filename
    )

    if not os.path.exists(file_path):

        return {
            "status": "error",
            "message": "Document not found"
        }, 404

    try:

        extracted_text = extract_text(
            file_path
        )

        medical_data = extract_medical_information(
            extracted_text
        )

        document_type = filename.rsplit(
            ".",
            1
        )[1].lower()

        new_document = Document(

            user_id=int(user_id),

            filename=filename,

            file_path=file_path,

            document_type=document_type,

            patient_name=
                medical_data.get(
                    "patient_name"
                ),

            patient_id=
                medical_data.get(
                    "patient_id"
                ),

            prescription_date=
                medical_data.get(
                    "date"
                ),

            extracted_text=extracted_text
        )

        db.session.add(
            new_document
        )

        db.session.flush()

        medicines = medical_data.get(
            "medicines",
            []
        )

        for medicine in medicines:

            new_medicine = DocumentMedicine(

                document_id=new_document.id,

                medicine_name=
                    medicine.get(
                        "name"
                    ),

                dosage=
                    medicine.get(
                        "dosage"
                    )
            )

            db.session.add(
                new_medicine
            )

        db.session.commit()

        medicine_list = []

        for medicine in medicines:

            medicine_list.append({

                "name":
                    medicine.get(
                        "name"
                    ),

                "dosage":
                    medicine.get(
                        "dosage"
                    )
            })

        return {

            "status": "success",

            "message":
                "Document processed successfully",

            "document": {

                "id":
                    new_document.id,

                "filename":
                    new_document.filename,

                "document_type":
                    new_document.document_type,

                "patient_name":
                    new_document.patient_name,

                "patient_id":
                    new_document.patient_id,

                "prescription_date":
                    new_document.prescription_date,

                "ocr_text":
                    new_document.extracted_text,

                "medicines":
                    medicine_list,

                "created_at":
                    new_document.created_at.isoformat()
                    if new_document.created_at
                    else None
            }

        }, 200

    except Exception as e:

        db.session.rollback()

        print(
            "Document processing error:",
            e
        )

        return {

            "status": "error",

            "message":
                "Failed to process document"

        }, 500


@document_bp.route(
    "/my-documents",
    methods=["GET"]
)
@jwt_required()
def my_documents():

    user_id = get_jwt_identity()

    documents = Document.query.filter_by(
        user_id=int(user_id)
    ).order_by(
        Document.created_at.desc()
    ).all()

    document_list = []

    for document in documents:

        medicines = DocumentMedicine.query.filter_by(
            document_id=document.id
        ).all()

        medicine_list = []

        for medicine in medicines:

            medicine_list.append({

                "id":
                    medicine.id,

                "name":
                    medicine.medicine_name,

                "dosage":
                    medicine.dosage
            })

        document_list.append({

            "id":
                document.id,

            "filename":
                document.filename,

            "document_type":
                document.document_type,

            "patient_name":
                document.patient_name,

            "patient_id":
                document.patient_id,

            "prescription_date":
                document.prescription_date,

            "medicines":
                medicine_list,

            "created_at":
                document.created_at.isoformat()
                if document.created_at
                else None
        })

    return {

        "status": "success",

        "count":
            len(document_list),

        "documents":
            document_list

    }, 200


@document_bp.route(
    "/document/<int:document_id>",
    methods=["GET"]
)
@jwt_required()
def get_document(document_id):

    user_id = get_jwt_identity()

    document = Document.query.filter_by(

        id=document_id,

        user_id=int(user_id)

    ).first()

    if not document:

        return {

            "status": "error",

            "message":
                "Document not found"

        }, 404

    medicines = DocumentMedicine.query.filter_by(
        document_id=document.id
    ).all()

    medicine_list = []

    for medicine in medicines:

        medicine_list.append({

            "id":
                medicine.id,

            "name":
                medicine.medicine_name,

            "dosage":
                medicine.dosage,

            "created_at":
                medicine.created_at.isoformat()
                if medicine.created_at
                else None
        })

    return {

        "status": "success",

        "document": {

            "id":
                document.id,

            "filename":
                document.filename,

            "document_type":
                document.document_type,

            "file_path":
                document.file_path,

            "patient_name":
                document.patient_name,

            "patient_id":
                document.patient_id,

            "prescription_date":
                document.prescription_date,

            "extracted_text":
                document.extracted_text,

            "medicines":
                medicine_list,

            "created_at":
                document.created_at.isoformat()
                if document.created_at
                else None
        }

    }, 200