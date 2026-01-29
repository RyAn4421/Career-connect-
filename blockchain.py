"""
Blockchain integration module for Certificate Storage using Ganache
"""

import json
import os
import hashlib
from web3 import Web3
from web3.exceptions import ContractLogicError
import logging
from config import config

logger = logging.getLogger(__name__)

class BlockchainManager:
    def __init__(self):
        self.web3 = None
        self.contract = None
        self.contract_address = None
        self.abi = None
        self.account = None
        self.private_key = None

        # Load deployment info if exists
        self.load_deployment_info()

        # Connect to Ganache
        self.connect_to_ganache()

    def load_deployment_info(self):
        """Load contract deployment information"""
        try:
            if os.path.exists('contract_deployment.json'):
                with open('contract_deployment.json', 'r') as f:
                    deployment_info = json.load(f)
                    self.contract_address = deployment_info.get('contract_address')
                    self.abi = deployment_info.get('abi')
                    logger.info(f"Loaded contract deployment info: {self.contract_address}")
        except Exception as e:
            logger.error(f"Failed to load deployment info: {e}")

    def connect_to_ganache(self):
        """Connect to Ganache blockchain"""
        try:
            # Get configuration
            app_config = config['default']()
            ganache_url = app_config.GANACHE_URL
            private_key = app_config.PRIVATE_KEY
            contract_address = app_config.CONTRACT_ADDRESS

            self.web3 = Web3(Web3.HTTPProvider(ganache_url))

            if self.web3.is_connected():
                logger.info("✅ Connected to Ganache")

                # Get account from private key
                account = self.web3.eth.account.from_key(private_key)
                self.account = account.address
                self.private_key = private_key
                logger.info(f"📋 Using account: {self.account}")

                # Initialize contract if deployment info exists
                if self.contract_address and self.abi:
                    self.contract = self.web3.eth.contract(
                        address=self.contract_address,
                        abi=self.abi
                    )
                    logger.info("✅ Contract initialized")
                else:
                    logger.error("❌ Contract deployment info not found")
            else:
                logger.error("❌ Failed to connect to Ganache")
        except Exception as e:
            logger.error(f"Failed to connect to Ganache: {e}")

    def is_connected(self):
        """Check if blockchain connection is active"""
        return self.web3 and self.web3.is_connected() and self.contract is not None

    def generate_certificate_hash(self, certificate_data):
        """Generate SHA-256 hash of certificate data"""
        data_string = json.dumps(certificate_data, sort_keys=True)
        return hashlib.sha256(data_string.encode()).hexdigest()

    def store_certificate_on_blockchain(self, certificate_data):
        """
        Store certificate on blockchain

        Args:
            certificate_data (dict): Certificate information

        Returns:
            dict: Transaction result with tx_hash and success status
        """
        if not self.is_connected():
            return {
                'success': False,
                'error': 'Blockchain not connected',
                'tx_hash': None
            }

        try:
            # Prepare certificate data
            cert_number = certificate_data['certificate_number']
            candidate_id = certificate_data['candidate_id']
            candidate_name = certificate_data['candidate_name']
            quiz_title = certificate_data['quiz_title']
            score = int(certificate_data['score'])
            certificate_hash = self.generate_certificate_hash(certificate_data)

            logger.info(f"Storing certificate {cert_number} on blockchain...")

            # Build transaction
            tx = self.contract.functions.issueCertificate(
                cert_number,
                candidate_id,
                candidate_name,
                quiz_title,
                score,
                certificate_hash
            ).build_transaction({
                'from': self.account,
                'gas': 300000,
                'gasPrice': self.web3.to_wei('20', 'gwei'),
                'nonce': self.web3.eth.get_transaction_count(self.account),
            })

            # Sign the transaction
            signed_tx = self.web3.eth.account.sign_transaction(tx, self.private_key)

            # Support different web3 versions: raw transaction bytes may be under
            # 'rawTransaction' or 'raw_transaction'. Try both.
            raw_tx = getattr(signed_tx, 'rawTransaction', None) or getattr(signed_tx, 'raw_transaction', None)
            if raw_tx is None:
                logger.error("Signed transaction object has no raw transaction attribute")
                raise Exception("Signed transaction has no raw transaction bytes")

            # Send raw transaction
            tx_hash = self.web3.eth.send_raw_transaction(raw_tx)

            # Wait for confirmation
            tx_receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)

            logger.info(f"✅ Certificate stored on blockchain: {tx_hash.hex()}")

            return {
                'success': True,
                'tx_hash': tx_hash.hex(),
                'block_number': tx_receipt.blockNumber,
                'certificate_hash': certificate_hash,
                'error': None
            }

        except ContractLogicError as e:
            logger.error(f"Contract error: {e}")
            return {
                'success': False,
                'error': f'Contract error: {str(e)}',
                'tx_hash': None
            }
        except Exception as e:
            logger.error(f"Failed to store certificate on blockchain: {e}")
            return {
                'success': False,
                'error': str(e),
                'tx_hash': None
            }

    def verify_certificate(self, certificate_number):
        """
        Verify certificate from blockchain

        Args:
            certificate_number (str): Certificate number to verify

        Returns:
            dict: Verification result
        """
        if not self.is_connected():
            return {
                'verified': False,
                'error': 'Blockchain not connected',
                'certificate_data': None
            }

        try:
            # Call verifyCertificate function
            result = self.contract.functions.verifyCertificate(certificate_number).call()

            is_valid = result[0]
            candidate_id = result[1]
            candidate_name = result[2]
            quiz_title = result[3]
            score = result[4]
            issue_date = result[5]
            certificate_hash = result[6]
            issuer = result[7]

            if is_valid:
                return {
                    'verified': True,
                    'certificate_data': {
                        'certificate_number': certificate_number,
                        'candidate_id': candidate_id,
                        'candidate_name': candidate_name,
                        'quiz_title': quiz_title,
                        'score': score,
                        'issue_date': issue_date,
                        'certificate_hash': certificate_hash,
                        'issuer': issuer
                    },
                    'error': None
                }
            else:
                return {
                    'verified': False,
                    'error': 'Certificate not found or revoked',
                    'certificate_data': None
                }

        except Exception as e:
            logger.error(f"Failed to verify certificate: {e}")
            return {
                'verified': False,
                'error': str(e),
                'certificate_data': None
            }

    def get_candidate_certificates(self, candidate_id):
        """
        Get all certificates for a candidate

        Args:
            candidate_id (int): Candidate ID

        Returns:
            list: List of certificate numbers
        """
        if not self.is_connected():
            return []

        try:
            certificate_numbers = self.contract.functions.getCandidateCertificates(candidate_id).call()
            return certificate_numbers
        except Exception as e:
            logger.error(f"Failed to get candidate certificates: {e}")
            return []

# Global blockchain manager instance
blockchain_manager = BlockchainManager()
