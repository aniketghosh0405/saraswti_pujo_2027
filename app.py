
import streamlit as st
import gspread
import qrcode
from urllib.parse import urlencode
from io import BytesIO
from datetime import datetime

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Saraswati Puja Membership",
    page_icon="🙏",
    layout="centered"
)

# --------------------------------
# GLOBAL VARIABLES
# --------------------------------

result = 1000

upi_id = "yourupi@okaxis"  # Replace with your actual UPI ID
payee_name = "Saraswati Puja 2027"

# --------------------------------
# GOOGLE SHEETS CONNECTION
# --------------------------------

@st.cache_resource
def connect_google_sheet():

    gc = gspread.service_account(
        filename="credentials.json"
    )

    sheet = gc.open_by_key(
        "YOUR_GOOGLE_SHEET_ID"
    ).sheet1

    return sheet

# --------------------------------
# FUNCTION
# --------------------------------

def saraswati_pujo_ks(num1):

    result = num1
    return result

# --------------------------------
# APPLICATION TITLE
# --------------------------------

st.title("🙏 Saraswati Puja 2027")

st.subheader("Membership Registration Form")

st.write("Please enter your membership details below.")

st.info(f"Default Membership Amount: ₹{result}")

# --------------------------------
# MEMBER DETAILS
# --------------------------------

with st.form("membership_form"):

    name = st.text_input("Enter your name")

    phone = st.text_input("Enter your phone number")

    extra_input = st.number_input(
        "Enter extra contribution (₹). Enter 0 if none.",
        min_value=0,
        value=0,
        step=100
    )

    submit = st.form_submit_button(
        "Generate Payment QR",
        type="primary"
    )

# --------------------------------
# GENERATE PAYMENT QR
# --------------------------------

if submit:

    if not name.strip():

        st.error("Please enter your name.")

    elif not phone.isdigit() or len(phone) != 10:

        st.error("Please enter a valid 10-digit phone number.")

    else:

        extra = saraswati_pujo_ks(extra_input)

        total_membership = result + extra

        st.session_state.pending_membership = {
            "name": name.strip(),
            "phone": phone,
            "default": result,
            "extra": extra,
            "total": total_membership
        }

        st.session_state.saved = False


# --------------------------------
# DISPLAY QR CODE
# --------------------------------

if st.session_state.get("pending_membership"):

    member = st.session_state.pending_membership

    st.divider()

    st.subheader("💳 Membership Payment")

    st.write("Member Name:", member["name"])

    st.write("Default Membership: ₹", member["default"])

    st.write("Extra Contribution: ₹", member["extra"])

    st.metric(
        "Total Amount Payable",
        f"₹{member['total']:,}"
    )

    # Create UPI payment URL

    upi_params = {
        "pa": upi_id,
        "pn": payee_name,
        "am": f"{member['total']:.2f}",
        "cu": "INR",
        "tn": "Saraswati Puja 2027 Membership"
    }

    upi_link = "upi://pay?" + urlencode(upi_params)

    # Generate QR code

    qr = qrcode.make(upi_link)

    qr_image = BytesIO()

    qr.save(qr_image, format="PNG")

    qr_image.seek(0)

    st.image(
        qr_image,
        caption="Scan using Google Pay / PhonePe / Paytm",
        width=250
    )

    st.info(
        "Please complete your payment and enter "
        "the UPI transaction reference number below."
    )

    # --------------------------------
    # PAYMENT REFERENCE
    # --------------------------------

    utr = st.text_input(
        "Enter UPI Transaction Reference Number"
    )

    if st.button("Save Membership Record"):

        if not utr.strip():

            st.error("Please enter your transaction reference number.")

        else:

            try:

                sheet = connect_google_sheet()

                sheet.append_row([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    member["name"],
                    member["phone"],
                    member["default"],
                    member["extra"],
                    member["total"],
                    utr.strip(),
                    "Pending Verification"
                ])

                st.success(
                    "Membership record saved successfully!"
                )

                st.warning(
                    "Payment is pending verification by the committee."
                )

                st.session_state.pending_membership = None
                st.session_state.saved = True

            except Exception as e:

                st.error(f"Google Sheets Error: {e}")


# --------------------------------
# SUCCESS MESSAGE
# --------------------------------

if st.session_state.get("saved"):

    st.success("Your membership registration has been recorded!")

    st.balloons()
