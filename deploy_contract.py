#!/usr/bin/env python3
"""
Deployment script for CertificateStorage smart contract on Ganache
"""

import json
import os
from web3 import Web3
from solcx import compile_source, install_solc
from config import config

def deploy_contract():
    # Install solc compiler (skip if already installed)
    try:
        print("Checking Solidity compiler...")
        install_solc('0.8.0')
        print("Solidity compiler installed/updated")
    except ConnectionError as e:
        print(f"Warning: Could not download solc compiler: {e}")
        print("Continuing with existing installation (if available)...")
    except Exception as e:
        print(f"Warning: {e}")
        print("Continuing with existing installation (if available)...")

    # Get configuration
    app_config = config['default']()
    ganache_url = app_config.GANACHE_URL

    # Connect to Ganache (local blockchain)
    print(f"Connecting to Ganache at: {ganache_url}")
    web3 = Web3(Web3.HTTPProvider(ganache_url))

    # Check connection
    if not web3.is_connected():
        print("❌ Failed to connect to Ganache. Make sure Ganache is running on http://127.0.0.1:7545")
        return None

    print("✅ Connected to Ganache")

    # Get accounts
    accounts = web3.eth.accounts
    if not accounts:
        print("❌ No accounts found in Ganache")
        return None

    deployer_account = accounts[0]  # Use first account
    print(f"📋 Using account: {deployer_account}")

    # Read contract source
    contract_path = "contracts/CertificateStorage.sol"
    if not os.path.exists(contract_path):
        print(f"❌ Contract file not found: {contract_path}")
        return None

    with open(contract_path, 'r') as file:
        contract_source = file.read()

    print("🔨 Compiling smart contract...")

    # Compile contract
    compiled_sol = compile_source(
        contract_source,
        output_values=['abi', 'bin'],
        solc_version='0.8.0'
    )

    # Get contract interface
    contract_interface = compiled_sol['<stdin>:CertificateStorage']

    # Get bytecode and abi
    bytecode = contract_interface['bin']
    abi = contract_interface['abi']

    print("📄 Contract compiled successfully")

    # Create contract instance
    CertificateStorage = web3.eth.contract(abi=abi, bytecode=bytecode)

    # Build transaction
    print("🚀 Deploying contract...")
    tx = CertificateStorage.constructor().build_transaction({
        'from': deployer_account,
        'gas': 3000000,
        'gasPrice': web3.to_wei('20', 'gwei'),
        'nonce': web3.eth.get_transaction_count(deployer_account),
    })

    # Send transaction (Ganache accounts are unlocked by default)
    try:
        tx_hash = web3.eth.send_transaction(tx)
        print(f"📦 Transaction sent: {tx_hash.hex()}")

        # Wait for transaction receipt
        print("⏳ Waiting for transaction confirmation...")
        tx_receipt = web3.eth.wait_for_transaction_receipt(tx_hash)

        contract_address = tx_receipt.contractAddress
        print(f"✅ Contract deployed successfully at: {contract_address}")

        # Save deployment info
        deployment_info = {
            'contract_address': contract_address,
            'abi': abi,
            'deployer': deployer_account,
            'network': 'ganache',
            'deployment_tx': tx_hash.hex()
        }

        with open('contract_deployment.json', 'w') as f:
            json.dump(deployment_info, f, indent=2)

        print("💾 Deployment info saved to contract_deployment.json")

        return contract_address, abi

    except Exception as e:
        print(f"❌ Deployment failed: {str(e)}")
        return None

if __name__ == "__main__":
    result = deploy_contract()
    if result:
        contract_address, abi = result
        print("\n" + "="*50)
        print("DEPLOYMENT SUMMARY")
        print("="*50)
        print(f"Contract Address: {contract_address}")
        print(f"Network: Ganache (Local)")
        print(f"ABI saved to: contract_deployment.json")
        print("="*50)
    else:
        print("❌ Deployment failed. Check the errors above.")
