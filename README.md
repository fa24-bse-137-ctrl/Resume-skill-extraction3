# Resume Skill Extractor: flat Streamlit deployment

Every deployment file is directly inside this folder; there are no subfolders. Upload these files to the root of a new GitHub repository, then deploy `app.py` on Streamlit Community Cloud.

This bundle contains the app, required Python modules, trained models, and sample resumes. It does not download a dataset or model at startup.

The interface displays the predicted professional category, detected skill count, skills in five groups (Sales & Marketing, Technical Development, Programming Languages, Design & Creative, and Soft Skills), and related skills suggested by the model.

Keep `scikit-learn==1.9.1` unchanged because the model artifacts were saved with that version.
