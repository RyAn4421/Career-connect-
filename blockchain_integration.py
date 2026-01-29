"""
Blockchain integration functions for Flask app
"""

from blockchain import blockchain_manager
from models.model import Certificate, db as _db
from flask import flash
import logging

logger = logging.getLogger(__name__)


def store_certificate_on_blockchain(certificate):
    """
    Store certificate data on blockchain when certificate is generated

    Args:
        certificate: Certificate model instance

    Returns:
        dict: Result with keys 'success', 'tx_hash', 'certificate_hash', 'error'
    """
    try:
        if not blockchain_manager.is_connected():
            logger.warning("Blockchain not connected - skipping blockchain storage")
            return {'success': False, 'error': 'Blockchain not connected', 'tx_hash': None}

        # Prepare certificate data for blockchain
        cert_data = {
            'certificate_number': certificate.certificate_number,
            'candidate_id': certificate.candidate_id,
            'candidate_name': f"{certificate.candidate.first_name} {certificate.candidate.last_name}",
            'quiz_title': certificate.quiz_title,
            'score': float(certificate.score),
            'issue_date': certificate.issue_date.isoformat() if certificate.issue_date else None
        }

        # Store on blockchain
        result = blockchain_manager.store_certificate_on_blockchain(cert_data)

        if isinstance(result, dict) and result.get('success'):
            # Update certificate record with blockchain info and persist
            certificate.blockchain_tx_hash = result.get('tx_hash')
            certificate.blockchain_cert_hash = result.get('certificate_hash')
            certificate.blockchain_stored = True
            try:
                _db.session.add(certificate)
                _db.session.commit()
            except Exception:
                _db.session.rollback()

            logger.info(f"Certificate {certificate.certificate_number} stored on blockchain: {result.get('tx_hash')}")
            return result
        else:
            # result may be a dict with 'error' or something else
            err = result.get('error') if isinstance(result, dict) else str(result)
            logger.error(f"Failed to store certificate on blockchain: {err}")
            return {'success': False, 'error': err, 'tx_hash': None}

    except Exception as e:
        logger.error(f"Error storing certificate on blockchain: {e}")
        return {'success': False, 'error': str(e), 'tx_hash': None}

def verify_certificate_from_blockchain(certificate_number):
    """
    Verify certificate from blockchain

    Args:
        certificate_number (str): Certificate number to verify

    Returns:
        dict: Verification result
    """
    try:
        if not blockchain_manager.is_connected():
            return {
                'verified': False,
                'error': 'Blockchain not connected',
                'blockchain_data': None
            }

        return blockchain_manager.verify_certificate(certificate_number)

    except Exception as e:
        logger.error(f"Error verifying certificate from blockchain: {e}")
        return {
            'verified': False,
            'error': str(e),
            'blockchain_data': None
        }

def get_blockchain_status():
    """
    Get blockchain connection status

    Returns:
        dict: Status information
    """
    return {
        'connected': blockchain_manager.is_connected(),
        'network': 'Ganache (Local)' if blockchain_manager.is_connected() else 'Disconnected',
        'contract_address': blockchain_manager.contract_address if blockchain_manager.contract else None
    }
