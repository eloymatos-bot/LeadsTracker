import os
from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config
from models.lead import Lead, DatabaseError

app = Flask(__name__)
app.config.from_object(Config)

# Ensure templates reload during development
app.config['TEMPLATES_AUTO_RELOAD'] = True

@app.errorhandler(DatabaseError)
def handle_database_error(error):
    """Global error handler for database connectivity issues."""
    print(f"DATABASE ERROR DETECTED: {error}")
    # Render index or leads with a warning about AWS RDS connectivity
    error_message = (
        "No se pudo conectar a la base de datos MySQL (AWS RDS). "
        "Por favor, verifique que la instancia de base de datos esté activa, "
        "que los Security Groups de AWS permitan el tráfico en el puerto 3306 desde su IP/EC2 "
        "y que las credenciales en el archivo .env sean correctas."
    )
    return render_template('error.html', message=error_message), 500

@app.route('/')
def index():
    """Renders the main registration form page with a Hero Section."""
    # List of services for the dropdown select field
    servicios = [
        "Desarrollo Web",
        "Consultoría TI",
        "Marketing Digital",
        "Soporte Técnico"
    ]
    return render_template('index.html', servicios=servicios)

@app.route('/register', methods=['POST'])
def register_lead():
    """Processes the registration of a new lead."""
    nombre = request.form.get('nombre', '').strip()
    correo = request.form.get('correo', '').strip()
    telefono = request.form.get('telefono', '').strip()
    interes = request.form.get('interes', '').strip()
    
    # 1. Field validation
    is_valid, err_msg = Lead.validate_fields(nombre, correo, telefono, interes)
    if not is_valid:
        flash(err_msg, 'error')
        # Keep input values to repopulate the form in case of error
        return render_template('index.html', 
                               servicios=["Desarrollo Web", "Consultoría TI", "Marketing Digital", "Soporte Técnico"],
                               form_data=request.form)
    
    try:
        # 2. Check for duplicate email
        if Lead.email_exists(correo):
            flash("Este correo electrónico ya está registrado.", 'error')
            return render_template('index.html', 
                                   servicios=["Desarrollo Web", "Consultoría TI", "Marketing Digital", "Soporte Técnico"],
                                   form_data=request.form)
        
        # 3. Create lead
        Lead.create(nombre, correo, telefono, interes)
        flash("¡Lead registrado con éxito! Nos pondremos en contacto pronto.", 'success')
        return redirect(url_for('index'))
        
    except DatabaseError as e:
        # Let the error handler display the DB configuration issue
        raise e

@app.route('/leads')
def list_leads():
    """Lists all registered leads in a dashboard table."""
    try:
        leads = Lead.get_all()
        return render_template('leads.html', leads=leads)
    except DatabaseError as e:
        raise e

@app.route('/leads/edit/<int:lead_id>', methods=['GET', 'POST'])
def edit_lead(lead_id):
    """Handles retrieval and update of a single lead by ID."""
    try:
        lead = Lead.get_by_id(lead_id)
        if not lead:
            flash("El lead no existe o ya fue eliminado.", 'error')
            return redirect(url_for('list_leads'))
            
        servicios = ["Desarrollo Web", "Consultoría TI", "Marketing Digital", "Soporte Técnico"]
        
        if request.method == 'POST':
            nombre = request.form.get('nombre', '').strip()
            correo = request.form.get('correo', '').strip()
            telefono = request.form.get('telefono', '').strip()
            interes = request.form.get('interes', '').strip()
            
            # Validate fields
            is_valid, err_msg = Lead.validate_fields(nombre, correo, telefono, interes)
            if not is_valid:
                flash(err_msg, 'error')
                return render_template('edit.html', lead=request.form, servicios=servicios, lead_id=lead_id)
            
            # Check duplicate email excluding current ID
            if Lead.email_exists(correo, exclude_id=lead_id):
                flash("Este correo electrónico ya está registrado por otro lead.", 'error')
                return render_template('edit.html', lead=request.form, servicios=servicios, lead_id=lead_id)
                
            # Perform update
            Lead.update(lead_id, nombre, correo, telefono, interes)
            flash("Lead actualizado correctamente.", 'success')
            return redirect(url_for('list_leads'))
            
        return render_template('edit.html', lead=lead, servicios=servicios, lead_id=lead_id)
        
    except DatabaseError as e:
        raise e

@app.route('/leads/delete/<int:lead_id>', methods=['POST'])
def delete_lead(lead_id):
    """Deletes a lead from the database."""
    try:
        success = Lead.delete(lead_id)
        if success:
            flash("Lead eliminado exitosamente.", 'success')
        else:
            flash("No se pudo encontrar el lead para eliminar.", 'error')
        return redirect(url_for('list_leads'))
    except DatabaseError as e:
        raise e

if __name__ == '__main__':
    # Flask runs locally on port 5000 by default
    app.run(host='0.0.0.0', port=5000, debug=True)
