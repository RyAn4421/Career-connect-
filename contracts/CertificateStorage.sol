// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CertificateStorage {
    // Struct to store certificate information
    struct Certificate {
        string certificateNumber;
        uint256 candidateId;
        string candidateName;
        string quizTitle;
        uint256 score;
        uint256 issueDate;
        string certificateHash;
        address issuer;
        bool isValid;
    }

    // Mapping from certificate number to certificate data
    mapping(string => Certificate) public certificates;

    // Mapping from candidate ID to array of their certificate numbers
    mapping(uint256 => string[]) public candidateCertificates;

    // Array to store all certificate numbers for easy enumeration
    string[] public allCertificateNumbers;

    // Events
    event CertificateIssued(
        string certificateNumber,
        uint256 candidateId,
        string candidateName,
        string quizTitle,
        uint256 score,
        uint256 issueDate,
        string certificateHash,
        address issuer
    );

    event CertificateRevoked(string certificateNumber, address revokedBy);

    // Modifier to check if certificate exists
    modifier certificateExists(string memory _certificateNumber) {
        require(certificates[_certificateNumber].isValid, "Certificate does not exist");
        _;
    }

    // Function to issue a new certificate
    function issueCertificate(
        string memory _certificateNumber,
        uint256 _candidateId,
        string memory _candidateName,
        string memory _quizTitle,
        uint256 _score,
        string memory _certificateHash
    ) public {
        // Check if certificate number already exists
        require(!certificates[_certificateNumber].isValid, "Certificate number already exists");

        // Validate inputs
        require(_candidateId > 0, "Invalid candidate ID");
        require(bytes(_candidateName).length > 0, "Candidate name cannot be empty");
        require(bytes(_quizTitle).length > 0, "Quiz title cannot be empty");
        require(_score >= 0 && _score <= 100, "Score must be between 0 and 100");
        require(bytes(_certificateHash).length > 0, "Certificate hash cannot be empty");

        // Create new certificate
        Certificate memory newCertificate = Certificate({
            certificateNumber: _certificateNumber,
            candidateId: _candidateId,
            candidateName: _candidateName,
            quizTitle: _quizTitle,
            score: _score,
            issueDate: block.timestamp,
            certificateHash: _certificateHash,
            issuer: msg.sender,
            isValid: true
        });

        // Store certificate
        certificates[_certificateNumber] = newCertificate;
        candidateCertificates[_candidateId].push(_certificateNumber);
        allCertificateNumbers.push(_certificateNumber);

        // Emit event
        emit CertificateIssued(
            _certificateNumber,
            _candidateId,
            _candidateName,
            _quizTitle,
            _score,
            block.timestamp,
            _certificateHash,
            msg.sender
        );
    }

    // Function to revoke a certificate
    function revokeCertificate(string memory _certificateNumber) public certificateExists(_certificateNumber) {
        // Only the issuer can revoke the certificate
        require(certificates[_certificateNumber].issuer == msg.sender, "Only issuer can revoke certificate");

        certificates[_certificateNumber].isValid = false;

        emit CertificateRevoked(_certificateNumber, msg.sender);
    }

    // Function to verify a certificate
    function verifyCertificate(string memory _certificateNumber) public view returns (
        bool isValid,
        uint256 candidateId,
        string memory candidateName,
        string memory quizTitle,
        uint256 score,
        uint256 issueDate,
        string memory certificateHash,
        address issuer
    ) {
        Certificate memory cert = certificates[_certificateNumber];

        return (
            cert.isValid,
            cert.candidateId,
            cert.candidateName,
            cert.quizTitle,
            cert.score,
            cert.issueDate,
            cert.certificateHash,
            cert.issuer
        );
    }

    // Function to get all certificates for a candidate
    function getCandidateCertificates(uint256 _candidateId) public view returns (string[] memory) {
        return candidateCertificates[_candidateId];
    }

    // Function to get certificate count for a candidate
    function getCandidateCertificateCount(uint256 _candidateId) public view returns (uint256) {
        return candidateCertificates[_candidateId].length;
    }

    // Function to get total number of certificates
    function getTotalCertificates() public view returns (uint256) {
        return allCertificateNumbers.length;
    }

    // Function to get certificate by index (for enumeration)
    function getCertificateByIndex(uint256 _index) public view returns (string memory) {
        require(_index < allCertificateNumbers.length, "Index out of bounds");
        return allCertificateNumbers[_index];
    }

    // Function to check if certificate exists
    function isCertificateExists(string memory _certificateNumber) public view returns (bool) {
        return certificates[_certificateNumber].isValid;
    }

    // Function to get certificate details by number
    function getCertificate(string memory _certificateNumber) public view certificateExists(_certificateNumber) returns (
        uint256 candidateId,
        string memory candidateName,
        string memory quizTitle,
        uint256 score,
        uint256 issueDate,
        string memory certificateHash,
        address issuer
    ) {
        Certificate memory cert = certificates[_certificateNumber];

        return (
            cert.candidateId,
            cert.candidateName,
            cert.quizTitle,
            cert.score,
            cert.issueDate,
            cert.certificateHash,
            cert.issuer
        );
    }
}
